import numpy as np
from sklearn.metrics.pairwise import linear_kernel
from model_loader import store


def format_product(asin: str, score: float, lookup: dict) -> dict:
    meta = lookup.get(asin, {})
    return {
        "parent_asin": asin,
        "title": meta.get("title", "Unknown Product"),
        "average_rating": round(float(meta.get("average_rating", 0.0)), 2),
        "total_users": int(meta.get("total_users", 0)),
        "score": round(float(score), 4),
    }


def recommend_similar_products(product_id: str, top_n: int = 8) -> list:
    artifacts = store.load_all()
    content_map = artifacts["content_product_map"]
    content_ids = artifacts["content_product_ids"]
    product_matrix = artifacts["product_matrix"]
    lookup = artifacts["product_lookup"]

    if product_id not in content_map:
        return []

    idx = content_map[product_id]
    scores = linear_kernel(product_matrix[idx], product_matrix).ravel()
    top_indices = np.argsort(scores)[::-1][1 : top_n + 1]

    return [
        format_product(str(content_ids[i]), float(scores[i]), lookup)
        for i in top_indices
    ]


def recommend_content_for_user(user_id: str, top_n: int = 8) -> list:
    artifacts = store.load_all()
    user_history = artifacts["user_history"]
    content_map = artifacts["content_product_map"]
    content_ids = artifacts["content_product_ids"]
    product_matrix = artifacts["product_matrix"]
    lookup = artifacts["product_lookup"]

    seen = set(user_history.get(user_id, []))
    indices = [content_map[pid] for pid in seen if pid in content_map]
    if not indices:
        return []

    scores = np.max(linear_kernel(product_matrix[indices], product_matrix), axis=0)
    scores[np.isin(content_ids, list(seen))] = -np.inf

    top_indices = np.argsort(scores)[::-1][:top_n]
    return [
        format_product(str(content_ids[i]), float(scores[i]), lookup)
        for i in top_indices
        if np.isfinite(scores[i])
    ]