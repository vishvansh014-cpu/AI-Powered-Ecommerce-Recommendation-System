import React from "react";

export default function Navbar({ activeTab, setActiveTab, backendStatus }) {
  return (
    <nav style={styles.nav}>
      <div style={styles.brand}>
        <span>Home & Kitchen AI Store</span>
        <span
          style={{
            ...styles.badge,
            background: backendStatus ? "#16a34a" : "#dc2626",
          }}
        >
          {backendStatus ? "API Connected" : "API Offline"}
        </span>
      </div>
      <div style={styles.links}>
        <button
          style={activeTab === "home" ? styles.activeBtn : styles.btn}
          onClick={() => setActiveTab("home")}
        >
          AI Recommender & Sentiment
        </button>
        <button
          style={activeTab === "products" ? styles.activeBtn : styles.btn}
          onClick={() => setActiveTab("products")}
        >
          Catalog Explorer
        </button>
      </div>
    </nav>
  );
}

const styles = {
  nav: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    padding: "14px 28px",
    background: "#0f172a",
    color: "#fff",
  },
  brand: {
    display: "flex",
    alignItems: "center",
    gap: "12px",
    fontWeight: "700",
    fontSize: "18px",
  },
  badge: {
    fontSize: "12px",
    padding: "3px 10px",
    borderRadius: "999px",
    color: "#fff",
  },
  links: { display: "flex", gap: "10px" },
  btn: {
    background: "transparent",
    color: "#cbd5e1",
    border: "1px solid #334155",
    padding: "8px 14px",
    borderRadius: "6px",
    cursor: "pointer",
  },
  activeBtn: {
    background: "#2563eb",
    color: "#fff",
    border: "1px solid #2563eb",
    padding: "8px 14px",
    borderRadius: "6px",
    cursor: "pointer",
  },
};