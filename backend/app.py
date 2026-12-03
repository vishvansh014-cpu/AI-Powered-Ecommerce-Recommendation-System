from flask import Flask, request, jsonify
from flask_cors import CORS
from model_loader import store
from sentiment import predict_sentiment
from content_recommender import (
    recommend_similar_products,
    recommend_content_for_user,
)
from collaborative_recommender import recommend_collaborative_for_user
from hybrid_recommender import recommend_hybrid_for_user

app = Flask(__name__)
CORS(app)

# Load all ML artifacts immediately on startup
artifacts = store.load_all()


@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "ok", "message": "Home & Kitchen AI Backend Running"})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "models_loaded": store.loaded,
        "total_products": len(artifacts["content_product_ids"]),
        "total_users": len(artifacts["user_history"]),
    })


@app.route("/api/sample-users", methods=["GET"])
def sample_users():
    active = [
        uid for uid, items in artifacts["user_history"].items()
        if len(items) >= 2
    ][:30]
    return jsonify({"users": active})


@app.route("/api/products", methods=["GET"])
def get_products():
    query = request.args.get("q", "").strip().lower()
    limit = int(request.args.get("limit", 24))
    df = artifacts["train_products"]

    if query:
        filtered = df[df["title"].str.lower().str.contains(query, na=False)]
    else:
        filtered = df.sort_values(
            by=["total_users", "average_rating"], ascending=False
        )

    items = []
    for _, row in filtered.head(limit).iterrows():
        items.append({
            "parent_asin": str(row["parent_asin"]),
            "title": str(row["title"]),
            "average_rating": round(float(row["average_rating"]), 2),
            "total_users": int(row["total_users"]),
        })
    return jsonify({"products": items})


@app.route("/api/sentiment", methods=["POST"])
def sentiment_endpoint():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "Review text is required"}), 400
    return jsonify(predict_sentiment(text))


@app.route("/api/recommend/user/<user_id>", methods=["GET"])
def recommend_user(user_id):
    mode = request.args.get("mode", "hybrid").lower()
    top_n = int(request.args.get("top_n", 8))

    if mode == "content":
        recs = recommend_content_for_user(user_id, top_n=top_n)
    elif mode == "collaborative":
        recs = recommend_collaborative_for_user(user_id, top_n=top_n)
    else:
        recs = recommend_hybrid_for_user(user_id, top_n=top_n)

    history_ids = artifacts["user_history"].get(user_id, [])
    lookup = artifacts["product_lookup"]
    history = [
        {
            "parent_asin": pid,
            "title": lookup.get(pid, {}).get("title", "Unknown Product"),
            "average_rating": round(
                float(lookup.get(pid, {}).get("average_rating", 0.0)), 2
            ),
        }
        for pid in history_ids
    ]

    return jsonify({
        "user_id": user_id,
        "mode": mode,
        "history": history,
        "recommendations": recs,
    })


@app.route("/api/recommend/product/<product_id>", methods=["GET"])
def recommend_product(product_id):
    top_n = int(request.args.get("top_n", 6))
    recs = recommend_similar_products(product_id, top_n=top_n)
    return jsonify({"product_id": product_id, "recommendations": recs})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)