import { useCallback, useEffect, useRef, useState } from "react";

const MESSAGES = {
  "not-allowed": "Microphone permission was denied. You can still type the text.",
  "service-not-allowed": "Speech recognition is blocked in this browser. Please type instead.",
  "no-speech": "No speech was heard. Try again, or type the sentence.",
  "audio-capture": "No microphone was found.",
  network: "The speech service could not be reached. Please type instead.",
  aborted: "Listening was stopped.",
};

function SpeechCtor() {
  if (typeof window === "undefined") return null;
  return window.SpeechRecognition || window.webkitSpeechRecognition || null;
}

export function useSpeechRecognition({ lang = "en-IN", onFinal } = {}) {
  const [supported, setSupported] = useState(false);
  const [listening, setListening] = useState(false);
  const [interim, setInterim] = useState("");
  const [error, setError] = useState("");
  const recRef = useRef(null);
  const onFinalRef = useRef(onFinal);
  onFinalRef.current = onFinal;

  useEffect(() => {
    setSupported(Boolean(SpeechCtor()));
  }, []);

  const stop = useCallback(() => {
    recRef.current?.stop();
    setListening(false);
  }, []);

  const start = useCallback(() => {
    const Ctor = SpeechCtor();
    if (!Ctor) {
      setSupported(false);
      setError("Voice input is not supported in this browser (the Web Speech API is available in Chrome and Edge). Please type instead.");
      return;
    }
    setError("");
    setInterim("");
    const rec = new Ctor();
    rec.lang = lang;
    rec.interimResults = true;
    rec.continuous = false;
    rec.onstart = () => setListening(true);
    rec.onend = () => {
      setListening(false);
      recRef.current = null;
    };
    rec.onerror = (event) => {
      setError(MESSAGES[event.error] ?? `Speech recognition error: ${event.error}`);
      setListening(false);
    };
    rec.onresult = (event) => {
      let interimText = "";
      let finalText = "";
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const piece = event.results[i][0].transcript;
        if (event.results[i].isFinal) finalText += piece;
        else interimText += piece;
      }
      if (interimText) setInterim(interimText);
      if (finalText) {
        setInterim("");
        onFinalRef.current?.(finalText.trim());
      }
    };
    recRef.current = rec;
    try {
      rec.start();
    } catch (err) {
      setError(err.message || "Could not start speech recognition.");
      setListening(false);
    }
  }, [lang]);

  return { supported, listening, interim, error, start, stop };
}
