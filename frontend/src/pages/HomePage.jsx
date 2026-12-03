import React, { useEffect, useState } from "react";
import {
  analyzeSentiment,
  fetchSampleUsers,
  fetchUserRecommendations,
} from "../services/api";
import ProductCard from "../component/ProductCard";

export default function HomePage() {
  const [reviewText, setReviewText] = useState("");
  const [sentimentResult, setSentimentResult] = useState(null);
  const [loadingSentiment, setLoadingSentiment] = useState(false);

  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState("");
  const [mode, setMode] = useState("hybrid");
  const [history, setHistory] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [loadingRecs, setLoadingRecs] = useState(false);

  useEffect(() => {
    fetchSampleUsers()
      .then((data) => {
        if (data.users?.length) {
          setUsers(data.users);
          setSelectedUser(data.users[0]);
        }
      })
      .catch(console.error);
  }, []);

  useEffect(() => {
    if (!selectedUser) return;
    setLoadingRecs(true);
    fetchUserRecommendations(selectedUser, mode, 8)
      .then((data) => {
        setHistory(data.history || []);
        setRecommendations(data.recommendations || []);
      })
      .catch(console.error)
      .finally(() => setLoadingRecs(false));
  }, [selectedUser, mode]);

  const handleSentimentSubmit = async (e) => {
    e.preventDefault();
    if (!reviewText.trim()) return;
    setLoadingSentiment(true);
    try {
      const res = await analyzeSentiment(reviewText);
      setSentimentResult(res);
    } finally {
      setLoadingSentiment(false);
    }
  };

  const badgeColor =
    sentimentResult?.sentiment === "Positive"
      ? "#16a34a"
      : sentimentResult?.sentiment === "Negative"
      ? "#dc2626"
      : "#d97706";

  return (
    <div style={{ maxWidth: "1150px", margin: "0 auto", padding: "24px" }}>
      <section style={styles.panel}>
        <h2 style={{ marginTop: 0 }}>1. Live Review Sentiment Analyzer</h2>
        <form
          onSubmit={handleSentimentSubmit}
          style={{ display: "flex", gap: "10px" }}
        >
          <input
            type="text"
            value={reviewText}
            onChange={(e) => setReviewText(e.target.value)}
            placeholder="Type a product review (e.g., 'The blender motor burned out after one week')..."
            style={styles.input}
          />
          <button
            type="submit"
            style={styles.primaryBtn}
            disabled={loadingSentiment}
          >
            {loadingSentiment ? "Analyzing..." : "Predict Sentiment"}
          </button>
        </form>

        {sentimentResult && (
          <div style={styles.resultBar}>
            <span style={{ ...styles.pill, background: badgeColor }}>
              {sentimentResult.sentiment} (
              {(sentimentResult.confidence * 100).toFixed(1)}%)
            </span>
            <span style={{ color: "#475569", fontSize: "13px" }}>
              Processed tokens: <code>{sentimentResult.cleaned_text}</code>
            </span>
          </div>
        )}
      </section>

      <section style={styles.panel}>
        <h2 style={{ marginTop: 0 }}>2. Personalized Product Recommendations</h2>
        <div style={styles.controls}>
          <div>
            <label style={styles.label}>Select User ID:</label>
            <select
              value={selectedUser}
              onChange={(e) => setSelectedUser(e.target.value)}
              style={styles.select}
            >
              {users.map((u) => (
                <option key={u} value={u}>
                  {u}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label style={styles.label}>Algorithm Mode:</label>
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              style={styles.select}
            >
              <option value="hybrid">Hybrid (Content + Collaborative)</option>
              <option value="content">Content-Based (TF-IDF)</option>
              <option value="collaborative">
                Collaborative Filtering (KNN)
              </option>
            </select>
          </div>
        </div>

        {history.length > 0 && (
          <div style={{ marginBottom: "20px" }}>
            <h4>User's Past Purchases ({history.length}):</h4>
            <ul
              style={{
                margin: 0,
                paddingLeft: "20px",
                color: "#334155",
                fontSize: "14px",
              }}
            >
              {history.map((item) => (
                <li key={item.parent_asin}>
                  {item.title} (Avg Rating: {item.average_rating})
                </li>
              ))}
            </ul>
          </div>
        )}

        <h4>Recommended For You:</h4>
        {loadingRecs ? (
          <p>Generating recommendations...</p>
        ) : recommendations.length === 0 ? (
          <p>No recommendations found for this user/mode combination.</p>
        ) : (
          <div style={styles.grid}>
            {recommendations.map((rec) => (
              <ProductCard key={rec.parent_asin} product={rec} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

const styles = {
  panel: {
    background: "#f8fafc",
    border: "1px solid #e2e8f0",
    borderRadius: "12px",
    padding: "20px",
    marginBottom: "24px",
  },
  input: {
    flex: 1,
    padding: "10px 14px",
    borderRadius: "6px",
    border: "1px solid #cbd5e1",
    fontSize: "14px",
  },
  primaryBtn: {
    padding: "10px 18px",
    background: "#2563eb",
    color: "#fff",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    fontWeight: "600",
  },
  resultBar: {
    marginTop: "14px",
    display: "flex",
    alignItems: "center",
    gap: "14px",
  },
  pill: {
    color: "#fff",
    padding: "5px 12px",
    borderRadius: "999px",
    fontWeight: "700",
    fontSize: "13px",
  },
  controls: {
    display: "flex",
    gap: "20px",
    flexWrap: "wrap",
    marginBottom: "18px",
  },
  label: {
    display: "block",
    fontSize: "13px",
    fontWeight: "600",
    marginBottom: "4px",
    color: "#334155",
  },
  select: {
    padding: "8px 12px",
    borderRadius: "6px",
    border: "1px solid #cbd5e1",
    minWidth: "240px",
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))",
    gap: "16px",
  },
};