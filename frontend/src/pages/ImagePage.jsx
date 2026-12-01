import { useState } from "react";
import { api } from "../api/client";
import ProbabilityList from "../components/ProbabilityList";

export default function ImagePage() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [over, setOver] = useState(false);

  const choose = (next) => {
    setFile(next);
    setResult(null);
    setError("");
    setPreview(next ? URL.createObjectURL(next) : "");
  };

  const classify = (next = file) => {
    if (!next) {
      setError("Choose a JPEG, PNG, WEBP or GIF image first.");
      return;
    }
    setLoading(true);
    setError("");
    api
      .classify(next)
      .then(setResult)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  return (
    <div>
      <p className="page-kicker">Practical 8</p>
      <h1>Image classification</h1>
      <p className="lede">
        A photograph is uploaded to POST /api/classify and scored on the CPU by MobileNetV2
        with ImageNet-1k V1 weights (1000 fixed classes). The model can only name classes it
        was trained on; anything outside that list is mapped to the nearest known class.
      </p>
      <div className="grid two">
        <div className="card">
          <div
            className={`drop ${over ? "over" : ""}`}
            onDragOver={(event) => { event.preventDefault(); setOver(true); }}
            onDragLeave={() => setOver(false)}
            onDrop={(event) => {
              event.preventDefault();
              setOver(false);
              const next = event.dataTransfer.files?.[0];
              if (next) choose(next);
            }}
            onClick={() => document.getElementById("image-input").click()}
            role="button"
            tabIndex={0}
          >
            Drop an image here, or click to choose a file
            <input
              id="image-input"
              type="file"
              accept="image/jpeg,image/png,image/webp,image/gif"
              hidden
              onChange={(event) => choose(event.target.files?.[0] || null)}
            />
          </div>
          {preview ? <img className="preview-img" src={preview} alt="Selected upload" /> : null}
          <div className="row" style={{ marginTop: 14 }}>
            <button className="btn" type="button" onClick={() => classify()} disabled={loading}>
              {loading ? "Classifying…" : "Classify image"}
            </button>
            {file ? <span className="mono muted">{file.name}</span> : null}
          </div>
        </div>
        <div className="card">
          {error ? <p className="error">{error}</p> : null}
          {loading ? <p className="muted">Running MobileNetV2 on the CPU…</p> : null}
          {result ? (
            <>
              <p>
                <span className="badge">{result.label}</span>{" "}
                <span className="mono">confidence {result.confidence.toFixed(4)}</span>
              </p>
              <p className="muted mono">{result.model} · {result.weights} · {result.image_width}×{result.image_height}</p>
              <ProbabilityList
                probabilities={Object.fromEntries((result.top_k || []).map((item) => [item.label, item.confidence]))}
              />
            </>
          ) : !loading ? (
            <p className="muted">Upload a photograph to see the top-5 ImageNet classes.</p>
          ) : null}
        </div>
      </div>
    </div>
  );
}
