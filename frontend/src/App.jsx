import { useEffect, useRef, useState } from "react";
// animated components from https://reactbits.dev (licence in components/reactbits)
import Aurora from "./components/reactbits/Aurora";
import BlurText from "./components/reactbits/BlurText";
import ClickSpark from "./components/reactbits/ClickSpark";
import ShinyText from "./components/reactbits/ShinyText";
import SpotlightCard from "./components/reactbits/SpotlightCard";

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

const PATHS = {
  play: <path d="M8 5.5v13l11-6.5z" fill="currentColor" stroke="none" />,
  send: <path d="M12 19V5M6 11l6-6 6 6" />,
  arrow: <path d="M5 12h14M13 6l6 6-6 6" />,
  plus: <path d="M12 5v14M5 12h14" />,
  link: <path d="M10 14a4 4 0 0 0 5.7 0l3-3A4 4 0 0 0 13 5.3l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3A4 4 0 0 0 11 18.7l1-1" />,
  up: <path d="M7 11v9H4v-9zM7 11l4-7c1.7 0 2.5 1.2 2.2 2.8L12.5 10H18a2 2 0 0 1 2 2.4l-1.3 6A2 2 0 0 1 16.700 20H7" />,
  down: <path d="M17 13V4h3v9zM17 13l-4 7c-1.7 0-2.5-1.2-2.2-2.8l.7-3.200H6a2 2 0 0 1-2-2.4l1.300-6A2 2 0 0 1 7.3 4H17" />,
  clock: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7.500V12l3 2" /></>,
  globe: <><circle cx="12" cy="12" r="8.5" /><path d="M3.5 12h17M12 3.500c5 5 5 12 0 17M12 3.500c-5 5-5 12 0 17" /></>,
  shield: <path d="M12 3.500l7 2.500v5.5c0 4.500-3 7.500-7 9-4-1.5-7-4.5-7-9V6zM9 12l2.200 2.200L15.500 10" />,
};

function Icon({ name }) {
  return (
    <svg className="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{PATHS[name]}</svg>
  );
}

const Brand = () => (
  <p className="brand"><span className="mark"><Icon name="play" /></span>Lecture Study Assistant</p>
);

const FEATURES = [
  ["clock", "Answers you can check", "Citations open the video at the moment the point is made."],
  ["globe", "Ask the way you talk", "English, Hindi or Hinglish. Follow-up questions work too."],
  ["shield", "Honest about gaps", "If the lecture does not cover it, you are told so."],
];

function Preview() {
  const layers = [[40, 80, 120, 160, 200], [70, 120, 170], [70, 120, 170], [95, 145]];
  return (
    <figure className="preview" aria-label="Example of an answer with a timestamp">
      <div className="window"><i /><i /><i /><span>Example</span></div>
      <div className="preview-body">
        <div className="preview-video">
          <svg viewBox="0 0 320 240" aria-hidden="true">
            {layers.slice(1).map((layer, l) => layers[l].flatMap((a) => layer.map((b) => (
              <line key={`${l}-${a}-${b}`} x1={40 + l * 80} y1={a} x2={120 + l * 80} y2={b} />
            ))))}
            {layers.map((layer, l) => layer.map((y) => <circle key={`${l}-${y}`} cx={40 + l * 80} cy={y} r="7" />))}
          </svg>
          <div className="scrub"><i /><b>17:37</b></div>
        </div>
        <div className="preview-chat">
          <p className="question">What is ReLU?</p>
          <p>ReLU stands for rectified linear unit. It takes the maximum of zero and the input.<sup className="ref">1</sup></p>
          <span className="stamp"><span><Icon name="play" /></span>17:37</span>
        </div>
      </div>
    </figure>
  );
}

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
                  <span><Icon name="play" /></span>{clock(c.start)}<em>source {c.n}</em>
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
                <Icon name={helpful ? "up" : "down"} />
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
      their products. Your questions, ratings, pasted transcripts and error reports are also saved to improve this app. Do not enter personal details.</p>
  );

  if (videos.length === 0) {
    const trySample = () => { setUrl(SAMPLE); load(SAMPLE); };
    return (
      <ClickSpark sparkColor="#f4ba6a" sparkSize={11} sparkRadius={22} style={{ height: "auto" }}>
      <div className="aurora" aria-hidden="true">
        <Aurora colorStops={["#7a3b1d", "#f4ba6a", "#c2553a"]} amplitude={0.9} blend={0.6} speed={0.6} />
      </div>
      <div className="landing">
        <header className="topbar">
          <Brand />
          <button className="chip" disabled={loading} onClick={trySample}>Try the sample</button>
        </header>

        <main className="hero">
          <p className="eyebrow"><i />
            <ShinyText text="Grounded in the lecture, not the internet" color="#a59d91" shineColor="#fff3dd" speed={3} delay={1} />
          </p>
          <div className="headline" role="heading" aria-level="1">
            <BlurText text="Ask your lecture" delay={110} className="line" />
            <BlurText text="anything." animateBy="letters" delay={60} className="line accent" />
          </div>
          <p className="lead">Paste a YouTube lecture and get clear answers, each linked to the
            moment it was said.</p>
          <form onSubmit={(e) => { e.preventDefault(); load(url, pasted); }}>
            <div className="pill glow">
              <Icon name="link" />
              <input value={url} onChange={(e) => setUrl(e.target.value)} aria-label="YouTube link"
                placeholder="Paste a YouTube link" required />
              <button className="primary" disabled={loading}>
                {loading ? "Loading…" : <>Start studying <Icon name="arrow" /></>}
              </button>
            </div>
            <details>
              <summary>Fetching failed? Paste the transcript</summary>
              <textarea rows={6} value={pasted} onChange={(e) => setPasted(e.target.value)}
                aria-label="Transcript" placeholder={"0:05 First line of the transcript\n0:12 Next line"} />
            </details>
          </form>
          {notice}
          {!loading && (
            <button className="sample" onClick={trySample}>
              Try a sample: how neural networks work <Icon name="arrow" />
            </button>
          )}
        </main>

        <Preview />

        <ul className="features">
          {FEATURES.map(([icon, title, text]) => (
            <li key={title}>
              <SpotlightCard spotlightColor="#f4ba6a" intensity={0.16} borderGlow={0.8}>
                <span className="badge"><Icon name={icon} /></span>
                <h3>{title}</h3>
                <p>{text}</p>
              </SpotlightCard>
            </li>
          ))}
        </ul>
        <footer>{privacy}</footer>
      </div>
      </ClickSpark>
    );
  }

  const isSample = videos.length === 1 && videos[0] === "aircAruvnKk";
  return (
    <div className="workspace">
      <header className="topbar">
        <Brand />
        <button className="chip" onClick={reset}><Icon name="plus" />New lecture</button>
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
        <div className="panel-head">
          <span className="live" />
          <p>Study chat</p>
          <small>{videos.length > 1 ? `${videos.length} lectures` : "Answers from this lecture only"}</small>
        </div>
        <div className="turns">
          {chat.length === 0 && (
            <div className="empty">
              <h2>What would you like to understand?</h2>
              <p>Every answer comes with timestamps you can play.</p>
              {isSample && SAMPLE_QUESTIONS.map((q) => (
                <button key={q} className="suggestion" onClick={() => ask(q)}>{q}<Icon name="arrow" /></button>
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
          <button className="primary send" disabled={asking || !question.trim()} aria-label="Ask"><Icon name="send" /></button>
        </form>
      </section>
    </div>
  );
}
