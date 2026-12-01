const BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

async function request(path, options = {}) {
  const isForm = typeof FormData !== "undefined" && options.body instanceof FormData;
  const headers = isForm
    ? { ...(options.headers || {}) }
    : { "Content-Type": "application/json", ...(options.headers || {}) };
  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const error = new Error(data.error || `Request failed (${res.status})`);
    error.status = res.status;
    error.data = data;
    throw error;
  }
  return data;
}

export const api = {
  health: () => request("/api/health"),
  metrics: () => request("/api/metrics"),
  metric: (id) => request(`/api/metrics/${id}`),
  sentiment: (text, source = "text") =>
    request("/api/sentiment", { method: "POST", body: JSON.stringify({ text, source }) }),
  iris: (payload) => request("/api/iris", { method: "POST", body: JSON.stringify(payload) }),
  classify: (file) => {
    const body = new FormData();
    body.append("image", file);
    return request("/api/classify", { method: "POST", body });
  },
  predictions: (kind) => request(`/api/predictions${kind ? `?kind=${encodeURIComponent(kind)}` : ""}`),
  deletePrediction: (id) => request(`/api/predictions/${id}`, { method: "DELETE" }),
  clearPredictions: () => request("/api/predictions", { method: "DELETE" }),
  stats: () => request("/api/stats"),
};
