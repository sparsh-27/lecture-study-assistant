import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function call(path, body) {
  const r = await fetch(API + path, body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await r.json();
  if (!r.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Request failed");
  return data;
}

const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

export default function App() {
  const [url, setUrl] = useState("");
  const [pasted, setPasted] = useState("");
  const [videos, setVideos] = useState([]);
  const [status, setStatus] = useState("");
  const [question, setQuestion] = useState("");
  const [chat, setChat] = useState([]);
  const [player, setPlayer] = useState(null);
  const [busy, setBusy] = useState(false);

  async function index(e) {
    e.preventDefault();
    setBusy(true);
    setStatus("Starting up. The first request can take a minute.");
    try {
      const { job_id } = await call("/index", { url, pasted: pasted || null });
      let job;
      do {
        await new Promise((r) => setTimeout(r, 1500));
        job = await call(`/jobs/${job_id}`);
        setStatus(`Indexing ${job.done} of ${job.total}`);
      } while (job.status === "running");
      setVideos(job.video_ids);
      setChat([]);
      setStatus([job.status === "done" ? "Ready." : "Failed.", ...job.errors].join(" "));
    } catch (err) {
      setStatus(err.message);
    }
    setBusy(false);
  }

  async function ask(e) {
    e.preventDefault();
    const q = question.trim();
    if (!q) return;
    setBusy(true);
    setQuestion("");
    try {
      const history = chat.slice(-3).map((m) => m.q);
      const a = await call("/ask", { question: q, video_ids: videos, history });
      setChat((c) => [...c, { q, a }]);
    } catch (err) {
      setStatus(err.message);
      setQuestion(q);
    }
    setBusy(false);
  }

  const play = (c) => setPlayer({ id: c.video_id.slice(-11), start: Math.floor(c.start) });

  return (
    <main style={{ maxWidth: 760, margin: "auto", padding: 16 }}>
      <h1>Lecture Study Assistant</h1>
      <p><small>Free AI services process your questions and transcripts, and may use them to improve their products. Do not enter personal details.</small></p>

      <form onSubmit={index}>
        <input style={{ width: "70%" }} value={url} onChange={(e) => setUrl(e.target.value)}
          placeholder="YouTube video or playlist link" required />
        <button disabled={busy}>Load</button>
        <details>
          <summary>Fetching failed? Paste the transcript</summary>
          <textarea rows={6} style={{ width: "100%" }} value={pasted}
            onChange={(e) => setPasted(e.target.value)} />
        </details>
      </form>
      <p>{status}</p>

      {player && (
        <iframe title="lecture" width="100%" height="380" allow="autoplay; fullscreen"
          src={`https://www.youtube.com/embed/${player.id}?start=${player.start}&autoplay=1`} />
      )}

      {chat.map((m, i) => (
        <div key={i}>
          <p><b>{m.q}</b></p>
          <p style={{ whiteSpace: "pre-wrap" }}>{m.a.text}</p>
          {m.a.citations.map((c) =>
            c.start === null ? (
              <blockquote key={c.n}>[{c.n}] {c.quote}</blockquote>
            ) : (
              <button key={c.n} onClick={() => play(c)}>[{c.n}] {clock(c.start)}</button>
            ))}
          <div>
            {[true, false].map((helpful) => (
              <button key={String(helpful)}
                onClick={() => call("/feedback", { question: m.q, answer: m.a.text.slice(0, 5000), helpful })
                  .then(() => setStatus("Thanks for the feedback."))
                  .catch((err) => setStatus(err.message))}>
                {helpful ? "👍" : "👎"}
              </button>
            ))}
          </div>
        </div>
      ))}

      {videos.length > 0 && (
        <form onSubmit={ask}>
          <input style={{ width: "80%" }} value={question} maxLength={500}
            onChange={(e) => setQuestion(e.target.value)} placeholder="Ask in English, Hindi or Hinglish" />
          <button disabled={busy}>Ask</button>
        </form>
      )}
    </main>
  );
}
