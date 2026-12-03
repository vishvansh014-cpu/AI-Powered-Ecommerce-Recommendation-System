import React, { useEffect, useState } from "react";
import Navbar from "./component/Navbar";
import HomePage from "./pages/HomePage";
import ProductsPage from "./pages/ProductsPage";
import { checkHealth } from "./services/api";

export default function App() {
  const [activeTab, setActiveTab] = useState("home");
  const [backendStatus, setBackendStatus] = useState(false);

  useEffect(() => {
    checkHealth()
      .then((res) => setBackendStatus(res.status === "ok"))
      .catch(() => setBackendStatus(false));
  }, []);

  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#f1f5f9",
        fontFamily: "system-ui, sans-serif",
      }}
    >
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        backendStatus={backendStatus}
      />
      {activeTab === "home" ? <HomePage /> : <ProductsPage />}
    </div>
  );
}