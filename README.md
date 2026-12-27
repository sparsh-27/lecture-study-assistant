# Lecture Study Assistant

Paste a YouTube lecture or playlist, ask questions, and get answers that link to the moment in the video where they are explained. Built on free services only.

## What it does

- Answers from the lecture transcript only, with timestamp citations
- Says so when the lectures do not cover a question
- Understands follow-up questions
- Summarises a whole video on request
- Works with English, Hindi and Hinglish questions
- Accepts a pasted transcript when captions cannot be fetched

## How it works

```
Once per video
  transcript -> timestamped chunks -> Gemini embeddings + BM25 -> Qdrant

Per question
  rewrite follow-up -> hybrid search (dense + BM25, rank fusion) -> rerank -> top 5
    -> answer with citations -> move each citation to the supporting line

Whole-video questions skip search and summarise passages spread across the video.
```

| Part | Used |
|---|---|
| API | FastAPI |
| Page | React, Vite |
| Vector database | Qdrant Cloud |
| Embeddings and answers | Gemini, with Groq as fallback |
| Reranker | FlashRank (ms-marco-TinyBERT-L-2-v2), on the server's CPU |
| Transcripts | Supadata, or youtube-transcript-api locally |

## Run it

Needs Python 3.12, Node 20+ and free keys for Gemini, Groq, Qdrant Cloud and Supadata.

```
cp .env.example .env          # add your keys
python -m venv .venv          # then activate it
pip install -r requirements.txt
uvicorn app.api:app --port 8000

cd frontend && npm install && npm run dev
```

Tests: `python -m pytest -q`

## Evaluation

`eval/` measures retrieval (hit@5, MRR) for dense, hybrid and reranked search, and checks refusals, citation accuracy, faithfulness and latency. The 50 drafted questions are still being checked by hand, so no results are reported yet.

```
python -m eval.testset
python -m eval.run
python -m eval.answers
```

## Limits

- 10 videos per playlist, 2 hours per video
- 20 questions per visitor per day, and a daily cap across all visitors
- Videos need captions
- Questions, ratings, pasted transcripts and error reports are stored; free AI services may use what they process
