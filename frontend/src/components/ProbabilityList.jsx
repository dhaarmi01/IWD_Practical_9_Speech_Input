export default function ProbabilityList({ probabilities = {} }) {
  const entries = Object.entries(probabilities);
  if (!entries.length) return null;
  return (
    <div className="prob-list">
      {entries.map(([label, value]) => (
        <div className="prob-row" key={label}>
          <span>{label}</span>
          <div className={`bar ${label}`}><span style={{ width: `${Math.round(value * 100)}%` }} /></div>
          <span className="mono">{value.toFixed(2)}</span>
        </div>
      ))}
    </div>
  );
}
