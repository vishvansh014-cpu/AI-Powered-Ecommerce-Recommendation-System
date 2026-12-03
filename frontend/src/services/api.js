const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api";

export async function checkHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error("Backend unreachable");
  return res.json();
}

export async function fetchSampleUsers() {
  const res = await fetch(`${API_BASE}/sample-users`);
  return res.json();
}

export async function fetchProducts(query = "", limit = 24) {
  const params = new URLSearchParams({ q: query, limit: String(limit) });
  const res = await fetch(`${API_BASE}/products?${params}`);
  return res.json();
}

export async function analyzeSentiment(text) {
  const res = await fetch(`${API_BASE}/sentiment`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  return res.json();
}

export async function fetchUserRecommendations(userId, mode = "hybrid", topN = 8) {
  const params = new URLSearchParams({ mode, top_n: String(topN) });
  const res = await fetch(
    `${API_BASE}/recommend/user/${encodeURIComponent(userId)}?${params}`
  );
  return res.json();
}

export async function fetchSimilarProducts(productId, topN = 6) {
  const params = new URLSearchParams({ top_n: String(topN) });
  const res = await fetch(
    `${API_BASE}/recommend/product/${encodeURIComponent(productId)}?${params}`
  );
  return res.json();
}