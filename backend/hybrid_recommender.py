import numpy as np
from sklearn.metrics.pairwise import linear_kernel
from model_loader import store


def recommend_hybrid_for_user(
    user_id: str, top_n: int = 8, content_weight: float = 0.5
) -> list:
    artifacts = store.load_all()
    user_history = artifacts["user_history"]
    content_map = artifacts["content_product_map"]
    content_ids = artifacts["content_product_ids"]
    product_matrix = artifacts["product_matrix"]
    product_map = artifacts["product_map"]
    cf_product_ids = artifacts["cf_product_ids"]
    knn_model = artifacts["knn_model"]
    user_item_sparse = artifacts["user_item_sparse"]
    lookup = artifacts["product_lookup"]

    seen = set(user_history.get(user_id, []))
    if not seen:
        return []

    content_scores = {}
    collab_scores = {}

    for pid in seen:
        if pid in content_map:
            idx = content_map[pid]
            scores = linear_kernel(product_matrix[idx], product_matrix).ravel()
            for i in np.argsort(scores)[::-1][1:21]:
                rec_id = str(content_ids[i])
                if rec_id not in seen:
                    content_scores[rec_id] = max(
                        content_scores.get(rec_id, 0.0), float(scores[i])
                    )

        if pid in product_map:
            p_idx = product_map[pid]
            n_neighbors = min(21, len(cf_product_ids))
            distances, indices = knn_model.kneighbors(
                user_item_sparse.T[p_idx], n_neighbors=n_neighbors
            )
            for idx, dist in zip(indices[0], distances[0]):
                rec_id = str(cf_product_ids[idx])
                if rec_id not in seen:
                    collab_scores[rec_id] = max(
                        collab_scores.get(rec_id, 0.0), float(1.0 - dist)
                    )

    candidates = set(content_scores.keys()) | set(collab_scores.keys())
    collab_weight = 1.0 - content_weight
    results = []

    for pid in candidates:
        c_score = content_scores.get(pid, 0.0)
        cf_score = collab_scores.get(pid, 0.0)
        h_score = (content_weight * c_score) + (collab_weight * cf_score)
        meta = lookup.get(pid, {})
        results.append({
            "parent_asin": pid,
            "title": meta.get("title", "Unknown Product"),
            "average_rating": round(float(meta.get("average_rating", 0.0)), 2),
            "total_users": int(meta.get("total_users", 0)),
            "content_score": round(c_score, 4),
            "collaborative_score": round(cf_score, 4),
            "score": round(h_score, 4),
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_n]