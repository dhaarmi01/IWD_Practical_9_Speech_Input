import { useEffect, useState } from "react";
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from "chart.js";
import { api } from "../api/client";
import ConfusionMatrix from "../components/ConfusionMatrix";

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

export default function PerformancePage() {
  const [models, setModels] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .metrics()
      .then((data) => setModels(data.models || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <p className="page-kicker">Practical 7</p>
      <h1>Model performance</h1>
      <p className="lede">
        Accuracy, precision, recall, F1-score and confusion matrices are computed with
        scikit-learn on the same labelled hold-out sets used in Practicals 4 and 5, then
        served from GET /api/metrics.
      </p>
      {loading ? <p className="muted">Loading metrics…</p> : null}
      {error ? <p className="error">{error}</p> : null}
      {models.map((model) => (
        <article className="card" key={model.id} style={{ marginBottom: 20 }} id={model.id}>
          <h2>{model.name}</h2>
          <p className="muted">
            {model.algorithm} · test n={model.n_test} · source: {model.source}
          </p>
          <div className="grid stats">
            <Tiny label="Accuracy" value={model.accuracy} />
            <Tiny label="Macro P" value={model.macro_precision} />
            <Tiny label="Macro R" value={model.macro_recall} />
            <Tiny label="Macro F1" value={model.macro_f1} />
            <Tiny label="Weighted F1" value={model.weighted_f1} />
          </div>
          <div className="grid two" style={{ marginTop: 16 }}>
            <div>
              <h3>Confusion matrix</h3>
              <ConfusionMatrix labels={model.labels} matrix={model.confusion_matrix} />
            </div>
            <div>
              <h3>Per-class F1</h3>
              <ClassChart model={model} />
              <table className="table">
                <thead>
                  <tr><th>Class</th><th>P</th><th>R</th><th>F1</th><th>n</th></tr>
                </thead>
                <tbody>
                  {model.labels.map((label) => {
                    const row = model.per_class[label];
                    return (
                      <tr key={label}>
                        <td>{label}</td>
                        <td>{row.precision}</td>
                        <td>{row.recall}</td>
                        <td>{row.f1}</td>
                        <td>{row.support}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
          {model.accuracy_by_confidence ? (
            <p className="muted" style={{ marginTop: 12 }}>
              Accuracy by confidence:{" "}
              {model.accuracy_by_confidence.map((bucket) => (
                <span key={bucket.bucket}>
                  {bucket.bucket} {bucket.accuracy === null ? "n=0" : `${(bucket.accuracy * 100).toFixed(1)}% (n=${bucket.n})`};{" "}
                </span>
              ))}
            </p>
          ) : null}
        </article>
      ))}
    </div>
  );
}

function Tiny({ label, value }) {
  return (
    <div className="stat" style={{ marginTop: 12 }}>
      <div className="value">{value}</div>
      <div className="label">{label}</div>
    </div>
  );
}

function ClassChart({ model }) {
  const id = `f1-${model.id}`;
  useEffect(() => {
    const ctx = document.getElementById(id);
    if (!ctx) return undefined;
    const chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: model.labels,
        datasets: [{
          label: "F1",
          data: model.labels.map((label) => model.per_class[label].f1),
          backgroundColor: "#76b900",
          borderRadius: 8,
        }],
      },
      options: {
        responsive: true,
        plugins: { legend: { display: false } },
        scales: {
          y: { min: 0, max: 1, ticks: { color: "#9aa392" }, grid: { color: "rgba(118,185,0,0.12)" } },
          x: { ticks: { color: "#9aa392" }, grid: { display: false } },
        },
      },
    });
    return () => chart.destroy();
  }, [id, model]);
  return <canvas id={id} height="180" />;
}
