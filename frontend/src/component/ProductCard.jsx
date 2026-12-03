import React from "react";

export default function ProductCard({ product, onFindSimilar }) {
  return (
    <div style={styles.card}>
      <div style={styles.asin}>ASIN: {product.parent_asin}</div>
      <h4 style={styles.title}>{product.title}</h4>
      <div style={styles.meta}>
        <span>Rating: {product.average_rating} / 5</span>
        {product.total_users !== undefined && (
          <span>{product.total_users} reviews</span>
        )}
      </div>
      {product.score !== undefined && (
        <div style={styles.scoreBox}>
          <div>
            Match Score: <strong>{(product.score * 100).toFixed(1)}%</strong>
          </div>
          {product.content_score !== undefined && (
            <small style={{ color: "#64748b" }}>
              Content: {product.content_score} | Collab:{" "}
              {product.collaborative_score}
            </small>
          )}
        </div>
      )}
      {onFindSimilar && (
        <button style={styles.btn} onClick={() => onFindSimilar(product)}>
          Find Similar Products
        </button>
      )}
    </div>
  );
}

const styles = {
  card: {
    border: "1px solid #e2e8f0",
    borderRadius: "10px",
    padding: "16px",
    background: "#fff",
    display: "flex",
    flexDirection: "column",
    justifyContent: "space-between",
    gap: "10px",
    boxShadow: "0 1px 3px rgba(0,0,0,0.06)",
  },
  asin: { fontSize: "11px", color: "#64748b", fontFamily: "monospace" },
  title: { margin: 0, fontSize: "15px", color: "#0f172a", lineHeight: 1.4 },
  meta: {
    display: "flex",
    justifyContent: "space-between",
    fontSize: "13px",
    color: "#475569",
  },
  scoreBox: {
    background: "#f1f5f9",
    padding: "8px",
    borderRadius: "6px",
    fontSize: "13px",
  },
  btn: {
    marginTop: "6px",
    padding: "8px 12px",
    background: "#0f172a",
    color: "#fff",
    border: "none",
    borderRadius: "6px",
    cursor: "pointer",
    fontSize: "13px",
  },
};