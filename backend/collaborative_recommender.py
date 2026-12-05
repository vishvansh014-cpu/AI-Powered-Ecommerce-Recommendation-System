import numpy as np
import pandas as pd
from content_recommender import get_product_details


def _find_user_index(user_id, user_map):
    """Helper to find a user's row index in user_item_sparse regardless of how user_map is structured."""
    if isinstance(user_map, dict):
        if user_id in user_map and isinstance(user_map[user_id], (int, np.integer)):
            return int(user_map[user_id])
        for k, v in user_map.items():
            if v == user_id and isinstance(k, (int, np.integer)):
                return int(k)
    elif isinstance(user_map, (list, tuple, np.ndarray)):
        ids_list = list(user_map)
        if user_id in ids_list:
            return ids_list.index(user_id)
    return None


def _get_sample_user_id(user_map, user_history):
    """Helper to grab one valid user_id for testing."""
    if isinstance(user_map, dict) and len(user_map) > 0:
        first_key = next(iter(user_map))
        if isinstance(first_key, (int, np.integer)):
            return user_map[first_key]
        return first_key
    elif isinstance(user_history, dict) and len(user_history) > 0:
        return next(iter(user_history))
    return None


def get_popular_fallback_recommendations(models, top_n=5, exclude_ids=None):
    """
    Cold-start fallback for external / unknown user IDs not present in the dataset.
    Ranks catalog items using interaction counts and average ratings from user_item_sparse.
    """
    exclude_ids = set(exclude_ids or [])
    user_item_sparse = models.get("user_item_sparse")
    cf_product_ids = models.get("cf_product_ids")
    train_products = models.get("train_products")

    candidate_scores = {}

    if user_item_sparse is not None and cf_product_ids is not None:
        csc = user_item_sparse.tocsc()
        col_counts = np.diff(csc.indptr)
        col_sums = np.asarray(csc.sum(axis=0)).flatten()

        for col_idx, (count, total_rating) in enumerate(zip(col_counts, col_sums)):
            if count <= 0 or col_idx >= len(cf_product_ids):
                continue
            prod_id = cf_product_ids[col_idx]
            if prod_id in exclude_ids:
                continue
            avg_rating = float(total_rating) / float(count)
            popularity_score = avg_rating * np.log1p(float(count))
            candidate_scores[prod_id] = popularity_score

    if not candidate_scores and isinstance(train_products, pd.DataFrame) and not train_products.empty:
        id_col = next(
            (c for c in ["product_id", "asin", "item_id", "id", "ProductId"] if c in train_products.columns),
            None
        )
        if id_col:
            for _, row in train_products.head(top_n * 3).iterrows():
                pid = str(row[id_col])
                if pid not in exclude_ids:
                    rating = float(row.get("average_rating") or row.get("rating") or 4.5)
                    candidate_scores[pid] = rating

    ranked = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]
    recommendations = []
    for prod_id, score in ranked:
        item_info = get_product_details(prod_id, models)
        item_info["cf_score"] = round(float(score), 4)
        item_info["fallback_reason"] = "Popular top-rated item (external/new user)"
        recommendations.append(item_info)

    return recommendations


def get_collaborative_recommendations(user_id, models, top_n=5, n_neighbors=10):
    """
    Recommends top_n products for a given user_id using the trained KNN model.
    Supports external/new user IDs not present in the dataset via popularity fallback.
    """
    knn_model = models["knn_model"]
    user_item_sparse = models["user_item_sparse"]
    cf_product_ids = models["cf_product_ids"]
    user_map = models["user_map"]
    user_history = models.get("user_history", {})

    # 1. Locate the user's row index in the sparse matrix
    user_idx = _find_user_index(user_id, user_map)
    if user_idx is None:
        fallback_recs = get_popular_fallback_recommendations(models, top_n=top_n)
        return {
            "user_id": str(user_id),
            "is_external_user": True,
            "cold_start_strategy": "popular_items_fallback",
            "message": f"User ID '{user_id}' is not in the dataset. Showing top popular items.",
            "recommendations": fallback_recs,
        }

    # 2. Check if KNN was trained on users (rows) or items (columns)
    n_samples_fit = getattr(knn_model, "n_samples_fit_", user_item_sparse.shape[0])

    already_seen = set()
    if isinstance(user_history, dict) and user_id in user_history:
        already_seen = set(user_history[user_id])
    else:
        user_row_indices = user_item_sparse[user_idx].indices
        for col_idx in user_row_indices:
            if col_idx < len(cf_product_ids):
                already_seen.add(cf_product_ids[col_idx])

    candidate_scores = {}

    if n_samples_fit == user_item_sparse.shape[0]:
        k = min(n_neighbors + 1, n_samples_fit)
        distances, indices = knn_model.kneighbors(user_item_sparse[user_idx], n_neighbors=k)

        for dist, neighbor_idx in zip(distances.flatten(), indices.flatten()):
            if int(neighbor_idx) == user_idx:
                continue

            similarity = max(0.0, 1.0 - float(dist))
            neighbor_row = user_item_sparse[int(neighbor_idx)]
            for col_idx, rating in zip(neighbor_row.indices, neighbor_row.data):
                prod_id = cf_product_ids[int(col_idx)]
                if prod_id in already_seen:
                    continue
                candidate_scores[prod_id] = candidate_scores.get(prod_id, 0.0) + (similarity * float(rating))
    else:
        user_row = user_item_sparse[user_idx]
        for col_idx, rating in zip(user_row.indices, user_row.data):
            item_vector = user_item_sparse.T[int(col_idx)]
            k = min(n_neighbors + 1, n_samples_fit)
            distances, indices = knn_model.kneighbors(item_vector, n_neighbors=k)

            for dist, sim_item_idx in zip(distances.flatten(), indices.flatten()):
                prod_id = cf_product_ids[int(sim_item_idx)]
                if prod_id in already_seen:
                    continue
                similarity = max(0.0, 1.0 - float(dist))
                candidate_scores[prod_id] = candidate_scores.get(prod_id, 0.0) + (similarity * float(rating))

    ranked_products = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]

    recommendations = []
    for prod_id, score in ranked_products:
        item_info = get_product_details(prod_id, models)
        item_info["cf_score"] = round(float(score), 4)
        recommendations.append(item_info)

    return {
        "user_id": str(user_id),
        "is_external_user": False,
        "recommendations": recommendations,
    }