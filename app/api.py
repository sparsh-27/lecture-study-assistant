import time
import uuid
from functools import lru_cache

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.answering import answer_from_hits, summarise
from app.config import settings
from app.followup import standalone
from app.indexing import index_video
from app.limits import DailyLimiter
from app.links import parse_link
from app.llm import QuotaError
from app.pinpoint import pinpoint
from app.retrieval import retrieve
from app.schemas import Turn
from app.store import make_store
from app.transcripts import TranscriptError, fetch_transcript, parse_pasted, playlist_video_ids

app = FastAPI(title="Lecture Study Assistant")
app.add_middleware(CORSMiddleware, allow_origins=[settings.allowed_origin],
                   allow_methods=["*"], allow_headers=["*"])
jobs: dict[str, dict] = {}
ask_limit = DailyLimiter(settings.daily_questions)
index_limit = DailyLimiter(10)
ask_total = DailyLimiter(settings.daily_questions_total)
new_video_total = DailyLimiter(settings.daily_new_videos)


@lru_cache
def get_store():
    return make_store()


class IndexRequest(BaseModel):
    url: str
    pasted: str | None = Field(None, max_length=400_000)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    video_ids: list[str] = Field(min_length=1, max_length=10)
    history: list[Turn] = Field(default_factory=list, max_length=3)


class Feedback(BaseModel):
    question: str = Field(max_length=500)
    answer: str = Field(max_length=5000)
    helpful: bool


def visitor(request: Request):
    # visitors can write anything at the start of the header; only entries added by our proxies count
    hops = settings.trusted_proxies
    parts = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
    return parts[-hops] if hops and len(parts) >= hops else request.client.host


def spend_new_video():
    if not new_video_total.allow("all"):
        raise TranscriptError("Today's limit for new videos is reached. Try again tomorrow.")


def run_index(job_id, kind, ident, pasted):
    job, store = jobs[job_id], get_store()
    try:
        if kind == "video":
            ids = [ident]
        else:
            try:
                spend_new_video()  # listing a playlist also costs a credit
                ids = playlist_video_ids(ident, settings.max_playlist_videos)
            except TranscriptError as e:
                job["status"] = "failed"
                job["errors"].append(str(e))
                return
        job["total"] = len(ids)
        for vid in ids:
            try:
                if pasted:
                    spend_new_video()
                    # pasted text is unverified, so it gets a private ID and never replaces the shared cache
                    vid = f"p-{job_id[:8]}-{vid}"
                    index_video(store, vid, parse_pasted(pasted), "en")
                elif not store.has_video(vid):
                    spend_new_video()
                    segments, lang = fetch_transcript(vid)
                    if (segments[-1].end or 0) > settings.max_video_seconds:
                        raise TranscriptError("Videos longer than 2 hours are not supported.")
                    index_video(store, vid, segments, lang)
                job["video_ids"].append(vid)
            except (TranscriptError, ValueError, QuotaError) as e:
                job["errors"].append(f"{vid}: {e}")
            job["done"] += 1
        job["status"] = "done" if job["video_ids"] else "failed"
    except Exception as e:
        job["status"] = "failed"
        job["errors"].append("Indexing failed. Please try again.")
        store.log("error", {"where": "index", "detail": repr(e)})


@app.get("/health")
def health():
    get_store().ping()
    return {"ok": True}


@app.post("/index")
def start_index(body: IndexRequest, request: Request, tasks: BackgroundTasks):
    try:
        kind, ident = parse_link(body.url)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if body.pasted and kind != "video":
        raise HTTPException(400, "Paste a transcript with a single video link.")
    if not index_limit.allow(visitor(request)):
        raise HTTPException(429, "Daily indexing limit reached.")
    job_id = uuid.uuid4().hex
    jobs[job_id] = {"status": "running", "done": 0, "total": 1, "video_ids": [], "errors": []}
    tasks.add_task(run_index, job_id, kind, ident, body.pasted)
    return {"job_id": job_id}


@app.get("/jobs/{job_id}")
def job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Unknown job. The server may have restarted; index again.")
    return jobs[job_id]


def answer(store, body: AskRequest):
    question, tokens = standalone(body.question, body.history)
    result = answer_from_hits(question, retrieve(store, question, body.video_ids))
    if result.overview:
        tokens += result.tokens
        result = summarise(question, store.spread(body.video_ids, settings.overview_passages))
        result.overview = True
    result.tokens += tokens
    if not result.covered and len(body.video_ids) == 1:
        result.text = "This lecture does not cover that."
    return result


@app.post("/ask")
def ask(body: AskRequest, request: Request):
    if not ask_limit.allow(visitor(request)):
        raise HTTPException(429, "You have used today's questions. Come back tomorrow.")
    if not ask_total.allow("all"):
        raise HTTPException(429, "The app has reached today's free limit. Come back tomorrow.")
    store, start = get_store(), time.time()
    try:
        result = pinpoint(answer(store, body), store)
    except QuotaError as e:
        raise HTTPException(503, str(e))
    except Exception as e:
        store.log("error", {"where": "ask", "detail": repr(e)})
        raise HTTPException(500, "Something went wrong. Please try again.")
    store.log("ask", {"question": body.question, "covered": result.covered, "model": result.model,
                      "tokens": result.tokens, "seconds": time.time() - start,
                      # how many proxies added an address (not the addresses), to set TRUSTED_PROXIES
                      "forwarded": len([p for p in request.headers.get("x-forwarded-for", "").split(",") if p])})
    return result


@app.post("/feedback")
def feedback(body: Feedback, request: Request):
    if not index_limit.allow("fb:" + visitor(request)):
        raise HTTPException(429, "Feedback limit reached.")
    get_store().log("feedback", body.model_dump())
    return {"ok": True}
