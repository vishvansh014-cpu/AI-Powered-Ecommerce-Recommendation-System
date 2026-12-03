from model_loader import store
from content_recommender import format_product


def recommend_collaborative_for_user(user_id: str, top_n: int = 8) -> list:
    artifacts = store.load_all()
    user_map = artifacts["user_map"]
    user_history = artifacts["user_history"]
    product_map = artifacts["product_map"]
    cf_product_ids = artifacts["cf_product_ids"]
    knn_model = artifacts["knn_model"]
    user_item_sparse = artifacts["user_item_sparse"]
    lookup = artifacts["product_lookup"]

    if user_id not in user_map:
        return []

    seen = set(user_history.get(user_id, []))
    scores = {}

    for pid in seen:
        if pid not in product_map:
            continue
        p_idx = product_map[pid]
        n_neighbors = min(top_n + len(seen) + 5, len(cf_product_ids))
        distances, indices = knn_model.kneighbors(
            user_item_sparse.T[p_idx], n_neighbors=n_neighbors
        )
        for idx, dist in zip(indices[0], distances[0]):
            rec_id = str(cf_product_ids[idx])
            if rec_id in seen:
                continue
            sim = float(1.0 - dist)
            if sim > 0:
                scores[rec_id] = max(scores.get(rec_id, 0.0), sim)

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
    return [format_product(pid, score, lookup) for pid, score in ranked]