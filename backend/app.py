from flask import Flask, request, jsonify
from flask_cors import CORS

from model_loader import load_all_models
from sentiment import predict_sentiment
from content_recommender import get_content_recommendations, get_product_details
from collaborative_recommender import get_collaborative_recommendations
from hybrid_recommender import get_hybrid_recommendations

# 1. INITIALIZE THE FLASK APP
app = Flask(__name__)

# Allow frontend apps (React, HTML/JS, etc.) on other ports to call this API
CORS(app)

# 2. LOAD ALL TRAINED MODELS ONCE AT STARTUP
print("Starting Flask server and loading ML models into memory...")
MODELS = load_all_models()


# 3. HEALTH CHECK & SAMPLE IDs ROUTE (GET)
@app.route("/", methods=["GET"])
def home():
    """Confirms the server is running and lists available API endpoints."""
    return jsonify({
        "status": "online",
        "message": "AI-Powered E-Commerce Recommendation & Sentiment API is running.",
        "endpoints": {
            "GET /": "API health check and endpoint list",
            "GET /api/sample-ids": "Fetch a valid sample user_id and product_id for testing",
            "GET /api/product/<product_id>": "Fetch metadata for a single product_id",
            "POST /api/sentiment": "Predict review sentiment (JSON body: {'review': '...'})",
            "GET /api/recommend/content/<product_id>": "Content-based recommendations (?top_n=5)",
            "GET /api/recommend/collaborative/<user_id>": "Collaborative filtering recommendations (?top_n=5)",
            "POST /api/recommend/hybrid": "Hybrid recommendations (JSON body: {'user_id': '...', 'product_id': '...', 'top_n': 5, 'cf_weight': 0.5})",
        }
    })


@app.route("/api/sample-ids", methods=["GET"])
def sample_ids():
    """Returns a few real user_ids and product_ids from your dataset so you can test easily."""
    sample_products = [str(pid) for pid in list(MODELS["content_product_ids"])[:5]]

    user_map = MODELS["user_map"]
    if isinstance(user_map, dict):
        first_key = next(iter(user_map))
        if isinstance(first_key, int):
            sample_users = [str(user_map[k]) for k in list(user_map.keys())[:5]]
        else:
            sample_users = [str(k) for k in list(user_map.keys())[:5]]
    else:
        sample_users = [str(uid) for uid in list(user_map)[:5]]

    return jsonify({
        "sample_product_ids": sample_products,
        "sample_user_ids": sample_users,
    })


# 3B. SINGLE PRODUCT DETAILS ENDPOINT (GET)
@app.route("/api/product/<product_id>", methods=["GET"])
def product_details_route(product_id):
    """Returns metadata (title, brand, category, price, rating, image) for a product_id."""
    details = get_product_details(product_id)

    if not details or "error" in details:
        return jsonify({"error": f"Product ID '{product_id}' not found in catalog."}), 404

    return jsonify({
        "product_id": str(product_id),
        **details
    }), 200


# 4. SENTIMENT ANALYSIS ENDPOINT (POST)
@app.route("/api/sentiment", methods=["POST"])
def sentiment_route():
    """Analyzes a product review sent as JSON: {"review": "Great product!"}"""
    data = request.get_json(silent=True) or {}
    review_text = data.get("review", "")

    if not review_text or not str(review_text).strip():
        return jsonify({"error": "Missing 'review' field in JSON body."}), 400

    result = predict_sentiment(review_text, MODELS)
    if "error" in result:
        return jsonify(result), 400

    return jsonify(result), 200


# 5. CONTENT-BASED RECOMMENDATION ENDPOINT (GET)
@app.route("/api/recommend/content/<product_id>", methods=["GET"])
def content_recommend_route(product_id):
    """Returns similar products for a given product_id."""
    top_n = request.args.get("top_n", default=5, type=int)
    result = get_content_recommendations(product_id, MODELS, top_n=top_n)

    if "error" in result:
        return jsonify(result), 404

    return jsonify(result), 200


# 6. COLLABORATIVE FILTERING ENDPOINT (GET)
@app.route("/api/recommend/collaborative/<user_id>", methods=["GET"])
def collaborative_recommend_route(user_id):
    """Returns personalized KNN recommendations for a given user_id."""
    top_n = request.args.get("top_n", default=5, type=int)
    result = get_collaborative_recommendations(user_id, MODELS, top_n=top_n)

    if "error" in result:
        return jsonify(result), 404

    return jsonify(result), 200


# 7. HYBRID RECOMMENDATION ENDPOINT (POST)
@app.route("/api/recommend/hybrid", methods=["POST"])
def hybrid_recommend_route():
    """
    Combines user_id and/or product_id recommendations.
    Expected JSON body:
    {
        "user_id": "AEZCMRIVEZ2SVRZQ67MNFQ3HEKJA",
        "product_id": "0615638309",
        "top_n": 5,
        "cf_weight": 0.5
    }
    """
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    product_id = data.get("product_id")
    top_n = int(data.get("top_n", 5))
    cf_weight = float(data.get("cf_weight", 0.5))

    result = get_hybrid_recommendations(
        user_id=user_id,
        product_id=product_id,
        models=MODELS,
        top_n=top_n,
        cf_weight=cf_weight,
    )

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result), 200


# 8. START THE SERVER
if __name__ == "__main__":
    # use_reloader=False prevents Flask from loading the 8.7 GB models twice into RAM
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)