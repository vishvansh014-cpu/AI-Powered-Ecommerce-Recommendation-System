from flask import Flask, request, jsonify
from flask_cors import CORS

from model_loader import load_all_models
from sentiment import predict_sentiment
from content_recommender import get_content_recommendations, get_product_details
from collaborative_recommender import get_collaborative_recommendations, _find_user_index
from hybrid_recommender import get_hybrid_recommendations

app = Flask(__name__)
CORS(app)

print("Starting Flask server and loading ML models into memory...")
MODELS = load_all_models()


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "message": "AI-Powered E-Commerce Recommendation & Sentiment API is running.",
    })


@app.route("/api/sample-ids", methods=["GET"])
def sample_ids():
    sample_products = [str(pid) for pid in list(MODELS["content_product_ids"])[:10]]

    user_map = MODELS["user_map"]
    if isinstance(user_map, dict):
        first_key = next(iter(user_map))
        if isinstance(first_key, int):
            sample_users = [str(user_map[k]) for k in list(user_map.keys())[:10]]
        else:
            sample_users = [str(k) for k in list(user_map.keys())[:10]]
    else:
        sample_users = [str(uid) for uid in list(user_map)[:10]]

    return jsonify({
        "sample_product_ids": sample_products,
        "sample_user_ids": sample_users,
    })


@app.route("/api/user/<user_id>/history", methods=["GET"])
def user_history_route(user_id):
    """Checks if user_id is in the dataset or external, and returns past purchases if known."""
    user_idx = _find_user_index(user_id, MODELS["user_map"])
    if user_idx is None:
        return jsonify({
            "user_id": str(user_id),
            "is_external_user": True,
            "past_purchases": [],
            "message": f"External User ID '{user_id}' is not in the dataset (Cold-Start mode active)."
        }), 200

    user_history = MODELS.get("user_history", {})
    seen_ids = []
    if isinstance(user_history, dict) and user_id in user_history:
        seen_ids = list(user_history[user_id])
    else:
        sparse = MODELS["user_item_sparse"]
        cf_pids = MODELS["cf_product_ids"]
        for col_idx in sparse[user_idx].indices:
            if col_idx < len(cf_pids):
                seen_ids.append(cf_pids[col_idx])

    purchases = [get_product_details(pid, MODELS) for pid in seen_ids[:10]]
    return jsonify({
        "user_id": str(user_id),
        "is_external_user": False,
        "past_purchases": purchases,
    }), 200


@app.route("/api/product/<product_id>", methods=["GET"])
def product_details_route(product_id):
    details = get_product_details(product_id, MODELS)
    if not details or "error" in details:
        return jsonify({"error": f"Product ID '{product_id}' not found in catalog."}), 404
    return jsonify({"product_id": str(product_id), **details}), 200


@app.route("/api/sentiment", methods=["POST"])
def sentiment_route():
    data = request.get_json(silent=True) or {}
    review_text = data.get("review", "")
    if not review_text or not str(review_text).strip():
        return jsonify({"error": "Missing 'review' field in JSON body."}), 400

    result = predict_sentiment(review_text, MODELS)
    if "error" in result:
        return jsonify(result), 400
    return jsonify(result), 200


@app.route("/api/recommend/content/<product_id>", methods=["GET"])
def content_recommend_route(product_id):
    top_n = request.args.get("top_n", default=5, type=int)
    result = get_content_recommendations(product_id, MODELS, top_n=top_n)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result), 200


@app.route("/api/recommend/collaborative/<user_id>", methods=["GET"])
def collaborative_recommend_route(user_id):
    top_n = request.args.get("top_n", default=5, type=int)
    result = get_collaborative_recommendations(user_id, MODELS, top_n=top_n)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result), 200


@app.route("/api/recommend/hybrid", methods=["POST"])
def hybrid_recommend_route():
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    product_id = data.get("product_id")
    interest_query = data.get("interest_query")
    top_n = int(data.get("top_n", 5))
    cf_weight = float(data.get("cf_weight", 0.5))

    result = get_hybrid_recommendations(
        user_id=user_id,
        product_id=product_id,
        interest_query=interest_query,
        models=MODELS,
        top_n=top_n,
        cf_weight=cf_weight,
    )

    if "error" in result:
        return jsonify(result), 400
    return jsonify(result), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)