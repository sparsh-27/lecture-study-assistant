import { useEffect, useState } from "react";
import { motion, MotionConfig } from "motion/react";

/* Each layout places the tiles on a 6x4 grid: "column / span, row / span". */
const LAYOUTS = [
  { video: [1, 3, 1, 4], ask: [4, 3, 1, 2], time: [4, 1, 3, 2], lang: [5, 2, 3, 1], honest: [5, 2, 4, 1] },
  { video: [3, 4, 1, 3], ask: [1, 2, 1, 2], time: [1, 2, 3, 2], lang: [3, 2, 4, 1], honest: [5, 2, 4, 1] },
  { video: [1, 4, 2, 3], ask: [5, 2, 1, 3], time: [1, 2, 1, 1], lang: [3, 2, 1, 1], honest: [5, 2, 4, 1] },
];
const EXAMPLES = [
  { q: "What is ReLU?", a: "Rectified linear unit: the maximum of zero and the input.", at: "17:37" },
  { q: "What is the bias used for?", a: "It sets how high the weighted sum must be before a neuron activates.", at: "11:25" },
  { q: "Input layer mein kitne neurons hain?", a: "Input layer mein 784 neurons hain, har pixel ke liye ek.", at: "3:06" },
];
const still = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/* give it key={text}, so a new sentence starts typing from the beginning */
function Typed({ text }) {
  const [count, setCount] = useState(() => (still() ? text.length : 0));
  useEffect(() => {
    const timer = setInterval(() => setCount((c) => Math.min(c + 1, text.length)), 28);
    return () => clearInterval(timer);
  }, [text]);
  return <>{text.slice(0, count)}{count < text.length && <span className="caret" />}</>;
}

function Network() {
  const layers = [[40, 80, 120, 160, 200], [70, 120, 170], [70, 120, 170], [95, 145]];
  return (
    <svg viewBox="0 0 320 240" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      {layers.slice(1).map((layer, l) => layers[l].flatMap((a) => layer.map((b) => (
        <line key={`${l}-${a}-${b}`} x1={40 + l * 80} y1={a} x2={120 + l * 80} y2={b} />
      ))))}
      {layers.map((layer, l) => layer.map((y) => (
        <circle key={`${l}-${y}`} cx={40 + l * 80} cy={y} r="8" style={{ animationDelay: `${l * .35}s` }} />
      )))}
    </svg>
  );
}

export default function Bento() {
  const [step, setStep] = useState(0);
  useEffect(() => {
    if (still()) return;
    const timer = setInterval(() => setStep((s) => s + 1), 4800);
    return () => clearInterval(timer);
  }, []);

  const layout = LAYOUTS[step % LAYOUTS.length];
  const example = EXAMPLES[step % EXAMPLES.length];
  const tile = (name, order, children) => {
    const [col, cols, row, rows] = layout[name];
    return (
      <motion.div layout className={`tile ${name}`} style={{ gridColumn: `${col} / span ${cols}`, gridRow: `${row} / span ${rows}` }}
        initial={{ opacity: 0, y: -60 }} animate={{ opacity: 1, y: 0 }}
        transition={{ layout: { duration: 1, ease: [.65, 0, .35, 1] }, duration: .9, delay: order * .09, ease: [.2, 0, .05, 1] }}>
        <motion.div layout="position" className="tile-body">{children}</motion.div>
      </motion.div>
    );
  };

  return (
    <MotionConfig reducedMotion="user">
      <section className="bento" aria-label="Examples of questions and answers">
        {tile("video", 0, <><Network /><small>Example lecture</small></>)}
        {tile("ask", 1, <><h3><Typed key={example.q} text={example.q} /></h3><p>{example.a}</p></>)}
        {tile("time", 2, <><b key={example.at}>{example.at}</b><p>Every answer links to the moment it was said.</p></>)}
        {tile("lang", 3, <><h3>Ask the way you talk</h3><p>English, Hindi or Hinglish, with follow-ups.</p></>)}
        {tile("honest", 4, <><h3>Honest about gaps</h3><p>Not in the lecture? You are told so.</p></>)}
      </section>
    </MotionConfig>
  );
}
