import { useSpeechRecognition } from "../hooks/useSpeechRecognition";

export default function VoiceInput({ onTranscript, lang = "en-IN" }) {
  const speech = useSpeechRecognition({
    lang,
    onFinal: (text) => onTranscript?.(text),
  });

  return (
    <div className="voice-panel">
      <button
        type="button"
        className={`icon-btn ${speech.listening ? "listening" : ""}`}
        onClick={() => (speech.listening ? speech.stop() : speech.start())}
        aria-pressed={speech.listening}
        title={speech.supported ? "Start voice input" : "Web Speech API not available"}
      >
        {speech.listening ? "●" : "🎤"}
      </button>
      <div>
        <div className="mono muted">
          {speech.supported
            ? speech.listening
              ? "Listening… speak now"
              : "Speak / Web Speech API · en-IN"
            : "Voice input is not supported in this browser (the Web Speech API is available in Chrome and Edge). Type instead."}
        </div>
        {speech.interim ? <div className="interim">{speech.interim}</div> : null}
        {speech.error ? <p className="error" style={{ marginTop: 8 }}>{speech.error}</p> : null}
      </div>
    </div>
  );
}
