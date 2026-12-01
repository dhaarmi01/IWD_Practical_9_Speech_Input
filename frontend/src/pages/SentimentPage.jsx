import { useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import ProbabilityList from "../components/ProbabilityList";
import VoiceInput from "../components/VoiceInput";

const EXAMPLES = [
  ["Positive", "I really enjoyed this product."],
  ["Negative", "I am very disappointed with this product."],
  ["Neutral", "The meeting is scheduled for Monday afternoon."],
];

export default function SentimentPage() {
  const [text, setText] = useState("");
  const [source, setSource] = useState("text");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const timer = useRef(null);

  const run = (value, origin) => {
    const cleaned = value.trim();
    if (!cleaned) {
      setResult(null);
      setError("");
      return;
    }
    setLoading(true);
    setError("");
    api
      .sentiment(cleaned, origin)
      .then((data) => setResult(data))
      .catch((err) => {
        setResult(null);
        setError(err.message);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    clearTimeout(timer.current);
    timer.current = setTimeout(() => run(text, source), 400);
    return () => clearTimeout(timer.current);
  }, [text, source]);

  const onVoice = (transcript) => {
    setSource("voice");
    setText(transcript);
  };

  return (
    <div>
      <p className="page-kicker">Practical 6 and 9</p>
      <h1>Real-time sentiment</h1>
      <p className="lede">
        Text is sent to POST /api/sentiment as you type (debounced by 400 ms). The same
        field also accepts a transcript from the Web Speech API. The model is the
        TF-IDF + logistic regression pipeline trained in Practical 5.
      </p>
      <div className="grid two">
        <div className="card">
          <label htmlFor="sentiment-text">Write a short sentence</label>
          <textarea
            id="sentiment-text"
            value={text}
            onChange={(event) => {
              setSource("text");
              setText(event.target.value);
            }}
            placeholder="How do you feel about this product?"
          />
          <div className="examples">
            {EXAMPLES.map(([label, sentence]) => (
              <button key={label} type="button" className="chip" onClick={() => { setSource("text"); setText(sentence); }}>
                {label} example
              </button>
            ))}
          </div>
          <VoiceInput onTranscript={onVoice} />
        </div>
        <div className="card">
          {loading ? <p className="muted">Predicting…</p> : null}
          {error ? <p className="error">{error}</p> : null}
          {!loading && !error && !result ? <p className="muted">Start typing to see a live prediction.</p> : null}
          {result ? (
            <>
              <p>
                <span className={`badge ${result.label}`}>{result.label}</span>{" "}
                <span className="mono">confidence {result.confidence.toFixed(4)} · source {result.source}</span>
              </p>
              <ProbabilityList probabilities={result.probabilities} />
            </>
          ) : null}
        </div>
      </div>
    </div>
  );
}
