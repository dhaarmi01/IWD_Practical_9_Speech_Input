import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function HistoryPage() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");
  const [kind, setKind] = useState("");

  const load = (filter = kind) => {
    setError("");
    api
      .predictions(filter || undefined)
      .then((data) => setRows(data.predictions || []))
      .catch((err) => setError(err.message));
  };

  useEffect(() => { load(kind); }, [kind]);

  const remove = async (id) => {
    await api.deletePrediction(id);
    load();
  };

  const clearAll = async () => {
    if (!window.confirm("Clear every stored prediction on this machine?")) return;
    await api.clearPredictions();
    load();
  };

  return (
    <div>
      <p className="page-kicker">Practical 12</p>
      <h1>Prediction history</h1>
      <p className="lede">
        Each successful API call is stored in a local SQLite file on the server (no cloud
        database is required for the laboratory run). You can filter, delete one row, or clear the table.
      </p>
      <div className="row" style={{ marginBottom: 16 }}>
        {["", "sentiment", "iris", "image"].map((value) => (
          <button key={value || "all"} type="button" className={kind === value ? "btn" : "ghost"} onClick={() => setKind(value)}>
            {value || "All"}
          </button>
        ))}
        <button type="button" className="ghost" onClick={clearAll}>Clear all</button>
      </div>
      {error ? <p className="error">{error}</p> : null}
      <div className="card" style={{ overflowX: "auto" }}>
        <table className="table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Kind</th>
              <th>Label</th>
              <th>Confidence</th>
              <th>Source</th>
              <th>Input</th>
              <th>When (UTC)</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr><td colSpan="8" className="muted">No rows stored yet.</td></tr>
            ) : (
              rows.map((row) => (
                <tr key={row.id}>
                  <td className="mono">{row.id}</td>
                  <td><span className="badge">{row.kind}</span></td>
                  <td>{row.label}</td>
                  <td className="mono">{Number(row.confidence).toFixed(4)}</td>
                  <td>{row.source}</td>
                  <td className="preview">{row.input_preview}</td>
                  <td className="mono">{row.created_at}</td>
                  <td>
                    <button type="button" className="ghost" onClick={() => remove(row.id)}>Delete</button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
