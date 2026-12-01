import { useState } from "react";
import { api } from "../api/client";
import ProbabilityList from "../components/ProbabilityList";

const PRESETS = [
  { name: "Setosa", features: [5.1, 3.5, 1.4, 0.2] },
  { name: "Versicolor", features: [6.0, 2.9, 4.5, 1.5] },
  { name: "Virginica", features: [6.7, 3.0, 5.2, 2.3] },
];
const FIELDS = [
  ["sepal_length", "Sepal length (cm)"],
  ["sepal_width", "Sepal width (cm)"],
  ["petal_length", "Petal length (cm)"],
  ["petal_width", "Petal width (cm)"],
];

export default function IrisPage() {
  const [form, setForm] = useState({ sepal_length: 5.1, sepal_width: 3.5, petal_length: 1.4, petal_width: 0.2 });
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = (payload) => {
    setLoading(true);
    setError("");
    api
      .iris(payload)
      .then(setResult)
      .catch((err) => {
        setResult(null);
        setError(err.message);
      })
      .finally(() => setLoading(false));
  };

  return (
    <div>
      <p className="page-kicker">Practical 4 model</p>
      <h1>Iris classifier</h1>
      <p className="lede">
        Four numeric measurements are posted to /api/iris and classified by the random forest
        trained in Practical 4 (test accuracy 0.90 on 30 held-out flowers).
      </p>
      <div className="grid two">
        <form
          className="card"
          onSubmit={(event) => {
            event.preventDefault();
            submit(form);
          }}
        >
          {FIELDS.map(([key, label]) => (
            <p key={key}>
              <label htmlFor={key}>{label}</label>
              <input
                id={key}
                type="number"
                step="0.1"
                min="0"
                value={form[key]}
                onChange={(event) => setForm((prev) => ({ ...prev, [key]: event.target.value }))}
              />
            </p>
          ))}
          <div className="examples">
            {PRESETS.map((preset) => (
              <button
                key={preset.name}
                type="button"
                className="chip"
                onClick={() => {
                  const next = {
                    sepal_length: preset.features[0],
                    sepal_width: preset.features[1],
                    petal_length: preset.features[2],
                    petal_width: preset.features[3],
                  };
                  setForm(next);
                  submit(next);
                }}
              >
                {preset.name} sample
              </button>
            ))}
          </div>
          <button className="btn" type="submit" disabled={loading}>{loading ? "Predicting…" : "Predict species"}</button>
        </form>
        <div className="card">
          {error ? <p className="error">{error}</p> : null}
          {result ? (
            <>
              <p>
                <span className="badge">{result.label}</span>{" "}
                <span className="mono">confidence {result.confidence.toFixed(4)}</span>
              </p>
              <ProbabilityList probabilities={result.probabilities} />
            </>
          ) : (
            <p className="muted">Submit measurements, or try one of the three laboratory samples.</p>
          )}
        </div>
      </div>
    </div>
  );
}
