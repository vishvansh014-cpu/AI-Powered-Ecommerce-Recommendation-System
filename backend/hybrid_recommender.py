from content_recommender import get_content_recommendations, get_product_details
from collaborative_recommender import get_collaborative_recommendations


def _normalize_scores(score_dict):
    """
    Scales all scores in a {product_id: score} dictionary to a 0.0 - 1.0 range
    by dividing by the highest score. This allows fair blending between CF and Content scores.
    """
    if not score_dict:
        return {}
    max_score = max(score_dict.values())
    if max_score <= 0:
        return {pid: 0.0 for pid in score_dict}
    return {pid: (score / max_score) for pid, score in score_dict.items()}


def get_hybrid_recommendations(user_id=None, product_id=None, models=None, top_n=5, cf_weight=0.5):
    """
    Combines Collaborative Filtering (user-based) and Content-Based Filtering (item-based)
    using a weighted blend:
        hybrid_score = (cf_weight * norm_cf_score) + ((1 - cf_weight) * norm_content_score)
    """
    if not user_id and not product_id:
        return {"error": "Provide at least a 'user_id' or a 'product_id' for hybrid recommendations."}

    # Ensure cf_weight stays between 0.0 and 1.0
    cf_weight = max(0.0, min(1.0, float(cf_weight)))
    content_weight = 1.0 - cf_weight

    cf_scores = {}
    content_scores = {}

    # 1. Gather Collaborative Filtering candidates (if user_id is provided)
    if user_id:
        cf_result = get_collaborative_recommendations(user_id, models, top_n=top_n * 3)
        if "recommendations" in cf_result:
            for item in cf_result["recommendations"]:
                cf_scores[item["product_id"]] = item["cf_score"]

    # 2. Gather Content-Based candidates (if product_id is provided)
    if product_id:
        content_result = get_content_recommendations(product_id, models, top_n=top_n * 3)
        if "recommendations" in content_result:
            for item in content_result["recommendations"]:
                content_scores[item["product_id"]] = item["similarity_score"]

    # If neither model produced candidates (e.g., unknown user_id AND unknown product_id)
    if not cf_scores and not content_scores:
        return {
            "error": "No recommendations found. Both user_id and product_id were missing or unknown."
        }

    # 3. Normalize both score dictionaries to 0.0 - 1.0 so they blend fairly
    norm_cf = _normalize_scores(cf_scores)
    norm_content = _normalize_scores(content_scores)

    # Adjust effective weights automatically if only one source returned results (cold-start fallback)
    if norm_cf and not norm_content:
        effective_cf_w, effective_content_w = 1.0, 0.0
    elif norm_content and not norm_cf:
        effective_cf_w, effective_content_w = 0.0, 1.0
    else:
        effective_cf_w, effective_content_w = cf_weight, content_weight

    # 4. Combine all unique candidate product IDs and compute the weighted hybrid score
    all_candidate_ids = set(norm_cf.keys()) | set(norm_content.keys())
    blended = []

    for pid in all_candidate_ids:
        # Don't recommend the exact product the user is currently viewing
        if product_id and str(pid) == str(product_id):
            continue

        c_score = norm_cf.get(pid, 0.0)
        t_score = norm_content.get(pid, 0.0)
        hybrid_score = (effective_cf_w * c_score) + (effective_content_w * t_score)

        blended.append((pid, hybrid_score, cf_scores.get(pid, 0.0), content_scores.get(pid, 0.0)))

    # 5. Sort from highest hybrid_score to lowest and take top_n
    blended.sort(key=lambda x: x[1], reverse=True)
    top_items = blended[:top_n]

    recommendations = []
    for pid, h_score, raw_cf, raw_content in top_items:
        item_info = get_product_details(pid, models)
        item_info["hybrid_score"] = round(float(h_score), 4)
        item_info["cf_score"] = round(float(raw_cf), 4)
        item_info["content_score"] = round(float(raw_content), 4)
        recommendations.append(item_info)

    return {
        "user_id": str(user_id) if user_id else None,
        "source_product_id": str(product_id) if product_id else None,
        "weights": {
            "collaborative": round(effective_cf_w, 2),
            "content": round(effective_content_w, 2),
        },
        "recommendations": recommendations,
    }


# TESTING BLOCK (Runs only when you execute `python hybrid_recommender.py` directly)
if __name__ == "__main__":
    from model_loader import load_all_models
    from collaborative_recommender import _get_sample_user_id

    print("Loading models to test hybrid_recommender.py...")
    loaded_models = load_all_models()

    sample_user = _get_sample_user_id(loaded_models["user_map"], loaded_models["user_history"])
    sample_product = list(loaded_models["content_product_ids"])[0]

    print(f"\nTesting Hybrid Recommendations for User: {sample_user} | Viewing Product: {sample_product}")
    result = get_hybrid_recommendations(
        user_id=sample_user,
        product_id=sample_product,
        models=loaded_models,
        top_n=5,
        cf_weight=0.5,
    )

    print("\n--- Hybrid Recommendation Test Results ---")
    if "error" in result:
        print("Error:", result["error"])
    else:
        print("Applied Weights:", result["weights"])
        for rank, rec in enumerate(result["recommendations"], start=1):
            print(
                f"{rank}. ID: {rec['product_id']} | Hybrid: {rec['hybrid_score']} "
                f"(CF: {rec['cf_score']}, Content: {rec['content_score']})"
            )