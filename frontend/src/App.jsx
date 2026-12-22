import { useEffect, useRef, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const SAMPLE = "https://youtu.be/aircAruvnKk";
const SAMPLE_QUESTIONS = ["What is ReLU?", "What is the bias used for?", "Sigmoid function kyu use karte hain?"];

async function call(path, body) {
  let r;
  try {
    r = await fetch(API + path, body && {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error("Cannot reach the server. It may still be starting; try again in a minute.");
  }
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Request failed. Please try again.");
  return data;
}

const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const youtubeId = (videoId) => videoId.slice(-11); // pasted transcripts carry a prefix

/* Turns "[1, 5]" inside an answer into small buttons that jump to the cited moment. */
function AnswerText({ answer, onPlay }) {
  const byNumber = Object.fromEntries(answer.citations.map((c) => [c.n, c]));
  return answer.text.split(/(\[\d+(?:\s*,\s*\d+)*\])/).map((part, i) => {
    const numbers = part.match(/^\[(.+)\]$/)?.[1].split(",").map(Number);
    if (!numbers) return part;
    return numbers.map((n) => {
      const c = byNumber[n];
      if (!c || c.start === null) return <sup key={`${i}-${n}`} className="ref">{n}</sup>;
      return (
        <button key={`${i}-${n}`} className="ref" onClick={() => onPlay(c)} title={`Play from ${clock(c.start)}`}>
          {n}
        </button>
      );
    });
  });
}

function Message({ message, onPlay, onFeedback }) {
  const { q, a, error, vote } = message;
  const timed = a?.citations.filter((c) => c.start !== null) ?? [];
  const untimed = a?.citations.filter((c) => c.start === null) ?? [];
  return (
    <article className="turn">
      <p className="question">{q}</p>
      {!a && !error && (
        <div className="typing" aria-label="Searching the lecture"><i /><i /><i /></div>
      )}
      {error && <p className="notice error">{error}</p>}
      {a && (
        <div className={a.covered ? "answer" : "answer uncovered"}>
          <p><AnswerText answer={a} onPlay={onPlay} /></p>
          {timed.length > 0 && (
            <div className="stamps">
              {timed.map((c) => (
                <button key={c.n} className="stamp" onClick={() => onPlay(c)}>
                  <span>{c.n}</span> ▶ {clock(c.start)}
                </button>
              ))}
            </div>
          )}
          {untimed.map((c) => <blockquote key={c.n}>[{c.n}] {c.quote}</blockquote>)}
          <div className="votes">
            {[true, false].map((helpful) => (
              <button key={String(helpful)} className={vote === helpful ? "vote on" : "vote"}
                disabled={vote !== undefined} onClick={() => onFeedback(helpful)}
                aria-label={helpful ? "Helpful" : "Not helpful"}>
                {helpful ? "👍" : "👎"}
              </button>
            ))}
            {vote !== undefined && <span>Thanks for the feedback.</span>}
          </div>
        </div>
      )}
    </article>
  );
}

export default function App() {
  const [url, setUrl] = useState("");
  const [pasted, setPasted] = useState("");
  const [videos, setVideos] = useState([]);
  const [status, setStatus] = useState(null); // { text, error, progress }
  const [question, setQuestion] = useState("");
  const [chat, setChat] = useState([]);
  const [player, setPlayer] = useState(null);
  const [loading, setLoading] = useState(false);
  const [asking, setAsking] = useState(false);
  const end = useRef(null);
  const playerBox = useRef(null);

  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [chat]);

  async function load(link, transcript) {
    setLoading(true);
    setStatus({ text: "Starting up. The first request can take a minute.", progress: 0.08 });
    try {
      const { job_id } = await call("/index", { url: link, pasted: transcript || null });
      let job;
      do {
        await new Promise((r) => setTimeout(r, 1200));
        job = await call(`/jobs/${job_id}`);
        setStatus({ text: `Reading lecture ${Math.min(job.done + 1, job.total)} of ${job.total}`,
          progress: Math.max(0.15, job.done / job.total) });
      } while (job.status === "running");
      if (job.status !== "done") throw new Error(job.errors.join(" ") || "Could not load this link.");
      setVideos(job.video_ids);
      setPlayer({ id: youtubeId(job.video_ids[0]), start: 0, play: 0 });
      setChat([]);
      setStatus(job.errors.length ? { text: job.errors.join(" "), error: true } : null);
    } catch (err) {
      setStatus({ text: err.message, error: true });
    }
    setLoading(false);
  }

  async function ask(text) {
    const q = text.trim();
    if (!q || asking) return;
    setAsking(true);
    setQuestion("");
    const history = chat.filter((m) => m.a).slice(-3)
      .map((m) => ({ question: m.q, answer: m.a.text.slice(0, 5000) }));
    const id = Date.now();
    setChat((c) => [...c, { id, q }]);
    const update = (change) => setChat((c) => c.map((m) => (m.id === id ? { ...m, ...change } : m)));
    try {
      update({ a: await call("/ask", { question: q, video_ids: videos, history }) });
    } catch (err) {
      update({ error: err.message });
      setQuestion(q);
    }
    setAsking(false);
  }

  function play(c) {
    // "play" changes on every click, so the same timestamp can be replayed
    setPlayer((p) => ({ id: youtubeId(c.video_id), start: Math.floor(c.start), play: (p?.play ?? 0) + 1 }));
    playerBox.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  async function feedback(message, helpful) {
    try {
      await call("/feedback", { question: message.q, answer: message.a.text.slice(0, 5000), helpful });
      setChat((c) => c.map((m) => (m.id === message.id ? { ...m, vote: helpful } : m)));
    } catch (err) {
      setStatus({ text: err.message, error: true });
    }
  }

  function reset() {
    setVideos([]);
    setChat([]);
    setPlayer(null);
    setStatus(null);
    setUrl("");
    setPasted("");
  }

  const notice = status && (
    <div className={status.error ? "notice error" : "notice"} role="status">
      {status.text}
      {status.progress !== undefined && <div className="bar"><i style={{ width: `${status.progress * 100}%` }} /></div>}
    </div>
  );
  const privacy = (
    <p className="privacy">Free AI services process your questions and transcripts, and may use them to improve
      their products. Do not enter personal details.</p>
  );

  if (videos.length === 0) {
    return (
      <main className="landing">
        <p className="brand">Lecture Study Assistant</p>
        <h1>Ask your lecture <em>anything.</em></h1>
        <p className="lead">Paste a YouTube lecture. Get answers in English, Hindi or Hinglish,
          each linked to the moment it was said.</p>
        <form onSubmit={(e) => { e.preventDefault(); load(url, pasted); }}>
          <div className="pill">
            <input value={url} onChange={(e) => setUrl(e.target.value)} aria-label="YouTube link"
              placeholder="Paste a YouTube link" required />
            <button className="primary" disabled={loading}>{loading ? "Loading…" : "Start studying"}</button>
          </div>
          <details>
            <summary>Fetching failed? Paste the transcript</summary>
            <textarea rows={6} value={pasted} onChange={(e) => setPasted(e.target.value)}
              aria-label="Transcript" placeholder={"0:05 First line of the transcript\n0:12 Next line"} />
          </details>
        </form>
        {notice}
        {!loading && (
          <button className="chip" onClick={() => { setUrl(SAMPLE); load(SAMPLE); }}>
            Try a sample: how neural networks work →
          </button>
        )}
        {privacy}
      </main>
    );
  }

  const isSample = videos.length === 1 && videos[0] === "aircAruvnKk";
  return (
    <div className="workspace">
      <header>
        <p className="brand">Lecture Study Assistant</p>
        <button className="chip" onClick={reset}>New lecture</button>
      </header>

      <section className="stage" ref={playerBox}>
        {player && (
          <iframe key={player.play} title="Lecture video" allow="autoplay; fullscreen; picture-in-picture"
            src={`https://www.youtube.com/embed/${player.id}?start=${player.start}&autoplay=${player.play ? 1 : 0}`} />
        )}
        {videos.length > 1 && (
          <nav className="playlist" aria-label="Lectures">
            {videos.map((v, i) => (
              <button key={v} className={player?.id === youtubeId(v) ? "chip on" : "chip"}
                onClick={() => setPlayer((p) => ({ id: youtubeId(v), start: 0, play: (p?.play ?? 0) + 1 }))}>
                Lecture {i + 1}
              </button>
            ))}
          </nav>
        )}
        {notice}
        {privacy}
      </section>

      <section className="conversation">
        <div className="turns">
          {chat.length === 0 && (
            <div className="empty">
              <h2>What would you like to understand?</h2>
              <p>Answers come only from this lecture, with timestamps you can play.</p>
              {isSample && SAMPLE_QUESTIONS.map((q) => (
                <button key={q} className="chip" onClick={() => ask(q)}>{q}</button>
              ))}
            </div>
          )}
          {chat.map((m) => (
            <Message key={m.id} message={m} onPlay={play} onFeedback={(helpful) => feedback(m, helpful)} />
          ))}
          <div ref={end} />
        </div>
        <form className="composer pill" onSubmit={(e) => { e.preventDefault(); ask(question); }}>
          <input value={question} maxLength={500} onChange={(e) => setQuestion(e.target.value)}
            aria-label="Your question" placeholder="Ask a question" />
          <button className="primary" disabled={asking || !question.trim()}>Ask</button>
        </form>
      </section>
    </div>
  );
}
