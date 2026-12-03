import React, { useEffect, useState } from "react";
import { fetchProducts, fetchSimilarProducts } from "../services/api";
import ProductCard from "../component/ProductCard";

export default function ProductsPage() {
  const [query, setQuery] = useState("");
  const [products, setProducts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [similarProducts, setSimilarProducts] = useState([]);

  const loadProducts = (search = "") => {
    fetchProducts(search, 24)
      .then((data) => setProducts(data.products || []))
      .catch(console.error);
  };

  useEffect(() => {
    loadProducts();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    loadProducts(query);
  };

  const handleFindSimilar = async (product) => {
    setSelectedProduct(product);
    const data = await fetchSimilarProducts(product.parent_asin, 6);
    setSimilarProducts(data.recommendations || []);
  };

  return (
    <div style={{ maxWidth: "1150px", margin: "0 auto", padding: "24px" }}>
      <form
        onSubmit={handleSearch}
        style={{ display: "flex", gap: "10px", marginBottom: "24px" }}
      >
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search Home & Kitchen catalog (e.g., Coffee Maker, Blender, Cookware)..."
          style={{
            flex: 1,
            padding: "10px 14px",
            borderRadius: "6px",
            border: "1px solid #cbd5e1",
          }}
        />
        <button
          type="submit"
          style={{
            padding: "10px 18px",
            background: "#2563eb",
            color: "#fff",
            border: "none",
            borderRadius: "6px",
            cursor: "pointer",
          }}
        >
          Search
        </button>
      </form>

      {selectedProduct && (
        <div
          style={{
            background: "#eff6ff",
            border: "1px solid #bfdbfe",
            borderRadius: "12px",
            padding: "20px",
            marginBottom: "28px",
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <h3 style={{ marginTop: 0 }}>
              Similar to: {selectedProduct.title}
            </h3>
            <button
              onClick={() => setSelectedProduct(null)}
              style={{ cursor: "pointer" }}
            >
              Close
            </button>
          </div>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))",
              gap: "16px",
            }}
          >
            {similarProducts.map((item) => (
              <ProductCard key={item.parent_asin} product={item} />
            ))}
          </div>
        </div>
      )}

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))",
          gap: "16px",
        }}
      >
        {products.map((p) => (
          <ProductCard
            key={p.parent_asin}
            product={p}
            onFindSimilar={handleFindSimilar}
          />
        ))}
      </div>
    </div>
  );
}