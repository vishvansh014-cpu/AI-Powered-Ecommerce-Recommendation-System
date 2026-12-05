from content_recommender import (
    get_content_recommendations,
    get_keyword_content_recommendations,
    get_product_details,
)
from collaborative_recommender import (
    get_collaborative_recommendations,
    get_popular_fallback_recommendations,
    _find_user_index,
)


def _normalize_scores(score_dict):
    if not score_dict:
        return {}
    max_score = max(score_dict.values())
    if max_score <= 0:
        return {pid: 0.0 for pid in score_dict}
    return {pid: (score / max_score) for pid, score in score_dict.items()}


def get_hybrid_recommendations(
    user_id=None,
    product_id=None,
    interest_query=None,
    models=None,
    top_n=5,
    cf_weight=0.5,
):
    """
    Combines Collaborative Filtering and Content-Based Filtering.
    Supports external / new user IDs not present in the dataset.
    """
    if not user_id and not product_id and not interest_query:
        return {
            "error": "Provide at least a 'user_id', 'product_id', or 'interest_query'."
        }

    cf_weight = max(0.0, min(1.0, float(cf_weight)))
    content_weight = 1.0 - cf_weight

    cf_scores = {}
    content_scores = {}
    is_external_user = False

    # 1. Check whether user_id exists in the dataset
    if user_id:
        user_idx = _find_user_index(user_id, models["user_map"])
        if user_idx is None:
            is_external_user = True
        else:
            cf_result = get_collaborative_recommendations(user_id, models, top_n=top_n * 3)
            if "recommendations" in cf_result:
                for item in cf_result["recommendations"]:
                    cf_scores[item["product_id"]] = item["cf_score"]

    # 2. Gather Content-Based candidates (via seed product_id or external interest_query)
    if product_id:
        content_result = get_content_recommendations(product_id, models, top_n=top_n * 3)
        if "recommendations" in content_result:
            for item in content_result["recommendations"]:
                content_scores[item["product_id"]] = item["similarity_score"]

    if not content_scores and interest_query:
        kw_result = get_keyword_content_recommendations(interest_query, models, top_n=top_n * 3)
        if "recommendations" in kw_result:
            for item in kw_result["recommendations"]:
                content_scores[item["product_id"]] = item["similarity_score"]

    # 3. Cold-Start Popularity Fallback if external user provided no seed product or keyword
    if is_external_user and not cf_scores and not content_scores:
        fallback_items = get_popular_fallback_recommendations(models, top_n=top_n)
        norm_fallback = _normalize_scores({item["product_id"]: item["cf_score"] for item in fallback_items})
        recommendations = []
        for item in fallback_items:
            pid = item["product_id"]
            item["hybrid_score"] = round(float(norm_fallback.get(pid, 0.0)), 4)
            item["content_score"] = 0.0
            recommendations.append(item)

        return {
            "user_id": str(user_id),
            "is_external_user": True,
            "cold_start_strategy": "popular_items_fallback",
            "message": f"External User ID '{user_id}' is not in the dataset. Showing top popular items.",
            "weights": {"collaborative": 1.0, "content": 0.0},
            "recommendations": recommendations,
        }

    if not cf_scores and not content_scores:
        return {
            "error": "No recommendations found. Check that product_id or interest_query is valid."
        }

    # 4. Normalize and blend scores
    norm_cf = _normalize_scores(cf_scores)
    norm_content = _normalize_scores(content_scores)

    if norm_cf and not norm_content:
        effective_cf_w, effective_content_w = 1.0, 0.0
    elif norm_content and not norm_cf:
        effective_cf_w, effective_content_w = 0.0, 1.0
    else:
        effective_cf_w, effective_content_w = cf_weight, content_weight

    all_candidate_ids = set(norm_cf.keys()) | set(norm_content.keys())
    blended = []

    for pid in all_candidate_ids:
        if product_id and str(pid) == str(product_id):
            continue

        c_score = norm_cf.get(pid, 0.0)
        t_score = norm_content.get(pid, 0.0)
        hybrid_score = (effective_cf_w * c_score) + (effective_content_w * t_score)
        blended.append((pid, hybrid_score, cf_scores.get(pid, 0.0), content_scores.get(pid, 0.0)))

    blended.sort(key=lambda x: x[1], reverse=True)
    top_items = blended[:top_n]

    recommendations = []
    for pid, h_score, raw_cf, raw_content in top_items:
        item_info = get_product_details(pid, models)
        item_info["hybrid_score"] = round(float(h_score), 4)
        item_info["cf_score"] = round(float(raw_cf), 4)
        item_info["content_score"] = round(float(raw_content), 4)
        recommendations.append(item_info)

    response = {
        "user_id": str(user_id) if user_id else None,
        "is_external_user": is_external_user,
        "source_product_id": str(product_id) if product_id else None,
        "weights": {
            "collaborative": round(effective_cf_w, 2),
            "content": round(effective_content_w, 2),
        },
        "recommendations": recommendations,
    }
    if is_external_user:
        response["cold_start_strategy"] = "content_seed_fallback"
        response["message"] = (
            f"External User ID '{user_id}' is not in the dataset; "
            "personalized via Content-Based seed/interest matching."
        )

    return response