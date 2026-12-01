export default function ConfusionMatrix({ labels, matrix }) {
  if (!labels?.length || !matrix?.length) return null;
  const max = Math.max(...matrix.flat(), 1);
  return (
    <div>
      <table className="heat">
        <thead>
          <tr>
            <th></th>
            {labels.map((label) => (
              <th key={label}>{shorten(label)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, i) => (
            <tr key={labels[i]}>
              <th>{shorten(labels[i])}</th>
              {row.map((value, j) => {
                const intensity = value / max;
                const bg = `color-mix(in srgb, var(--accent) ${Math.round(intensity * 85)}%, var(--bg-raised))`;
                return (
                  <td key={`${i}-${j}`} style={{ background: bg }}>
                    {value}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="legend">Rows are the true labels; columns are the predicted labels. Darker cells have more test examples.</p>
    </div>
  );
}

function shorten(label) {
  return label.replace("Iris-", "");
}
