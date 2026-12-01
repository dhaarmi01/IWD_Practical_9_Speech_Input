import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Chart, BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from "chart.js";
import { api } from "../api/client";

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [metrics, setMetrics] = useState([]);
  const [error, setError] = useState("");

  const load = () => {
    setError("");
    Promise.all([api.stats(), api.metrics()])
      .then(([s, m]) => {
        setStats(s);
        setMetrics(m.models || []);
      })
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    load();
    const timer = setInterval(load, 8000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div>
      <p className="page-kicker">Laboratory overview</p>
      <h1>Intelligent Lab</h1>
      <p className="lede">
        A single web app that talks to the laboratory models in real time: sentiment analysis,
        Iris species classification, ImageNet image recognition, and a performance dashboard
        built from the measured Practical 4 and Practical 5 results.
      </p>
      {error ? <p className="error">{error}</p> : null}
      <div className="grid stats">
        <Stat label="Stored predictions" value={stats?.total ?? "—"} />
        <Stat label="Sentiment calls" value={stats?.by_kind?.sentiment ?? 0} />
        <Stat label="Iris calls" value={stats?.by_kind?.iris ?? 0} />
        <Stat label="Image calls" value={stats?.by_kind?.image ?? 0} />
      </div>
      <div className="grid two" style={{ marginTop: 22 }}>
        <div className="card">
          <h2>Model accuracy on held-out tests</h2>
          <p className="muted">These figures come from GET /api/metrics and are the same splits used in Practicals 4 and 5.</p>
          <AccuracyChart models={metrics} />
          <ul>
            {metrics.map((model) => (
              <li key={model.id}>
                {model.name}: accuracy {model.accuracy} · macro F1 {model.macro_f1} · n={model.n_test}
              </li>
            ))}
          </ul>
        </div>
        <div className="card">
          <h2>Recent activity</h2>
          {(stats?.recent || []).length === 0 ? (
            <p className="muted">No predictions stored yet. Try the Sentiment, Iris or Image pages.</p>
          ) : (
            <ul>
              {stats.recent.map((row) => (
                <li key={row.id}>
                  <span className="badge">{row.kind}</span> {row.label}{" "}
                  <span className="muted">({row.input_preview})</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
      <div className="grid cards" style={{ marginTop: 22 }}>
        <LinkCard to="/sentiment" title="Sentiment" body="Live text and voice predictions from the TF-IDF + logistic regression model." />
        <LinkCard to="/iris" title="Iris" body="Four measurements in, species out, using the Practical 4 random forest." />
        <LinkCard to="/image" title="Image" body="Upload a photograph and classify it with MobileNetV2 on the CPU." />
        <LinkCard to="/performance" title="Performance" body="Confusion matrices, per-class F1 and accuracy by confidence." />
      </div>
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="card stat">
      <div className="value">{value}</div>
      <div className="label">{label}</div>
    </div>
  );
}

function LinkCard({ to, title, body }) {
  return (
    <Link to={to} className="card" style={{ color: "inherit" }}>
      <h2>{title}</h2>
      <p className="muted">{body}</p>
    </Link>
  );
}

function AccuracyChart({ models }) {
  const canvasId = "dash-acc";
  const labels = useMemo(() => models.map((m) => m.name.replace("Sentiment ", "").replace("Iris ", "Iris ")), [models]);
  const values = useMemo(() => models.map((m) => m.accuracy), [models]);

  useEffect(() => {
    if (!models.length) return undefined;
    const ctx = document.getElementById(canvasId);
    if (!ctx) return undefined;
    const chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels,
        datasets: [{
          label: "Accuracy",
          data: values,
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
  }, [labels, values, models.length]);

  return <canvas id={canvasId} height="160" />;
}
