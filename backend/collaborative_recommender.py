import numpy as np
from content_recommender import get_product_details


def _find_user_index(user_id, user_map):
    """Helper to find a user's row index in user_item_sparse regardless of how user_map is structured."""
    if isinstance(user_map, dict):
        # Case A: {user_id: index}
        if user_id in user_map and isinstance(user_map[user_id], (int, np.integer)):
            return int(user_map[user_id])
        # Case B: {index: user_id}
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
        # If key is an int index, return its value; otherwise return the key itself
        if isinstance(first_key, (int, np.integer)):
            return user_map[first_key]
        return first_key
    elif isinstance(user_history, dict) and len(user_history) > 0:
        return next(iter(user_history))
    return None


def get_collaborative_recommendations(user_id, models, top_n=5, n_neighbors=10):
    """
    Recommends top_n products for a given user_id using the trained KNN model
    and user-item interaction matrix.
    """
    knn_model = models["knn_model"]
    user_item_sparse = models["user_item_sparse"]
    cf_product_ids = models["cf_product_ids"]
    user_map = models["user_map"]
    user_history = models.get("user_history", {})

    # 1. Locate the user's row index in the sparse matrix
    user_idx = _find_user_index(user_id, user_map)
    if user_idx is None:
        return {"error": f"User ID '{user_id}' not found in collaborative filtering model."}

    # 2. Check if KNN was trained on users (rows) or items (columns)
    n_samples_fit = getattr(knn_model, "n_samples_fit_", user_item_sparse.shape[0])

    # Get items the user has already interacted with so we don't recommend duplicates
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
        # USER-BASED KNN: Find users with the closest rating/purchase history
        k = min(n_neighbors + 1, n_samples_fit)
        distances, indices = knn_model.kneighbors(user_item_sparse[user_idx], n_neighbors=k)

        for dist, neighbor_idx in zip(distances.flatten(), indices.flatten()):
            if int(neighbor_idx) == user_idx:
                continue  # Skip the user themselves

            # Convert distance to similarity (cosine distance -> similarity = 1 - dist)
            similarity = max(0.0, 1.0 - float(dist))

            neighbor_row = user_item_sparse[int(neighbor_idx)]
            for col_idx, rating in zip(neighbor_row.indices, neighbor_row.data):
                prod_id = cf_product_ids[int(col_idx)]
                if prod_id in already_seen:
                    continue
                candidate_scores[prod_id] = candidate_scores.get(prod_id, 0.0) + (similarity * float(rating))
    else:
        # ITEM-BASED KNN: Find items closest to the items this user already interacted with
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

    # 3. Sort candidate products from highest score to lowest
    ranked_products = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]

    recommendations = []
    for prod_id, score in ranked_products:
        item_info = get_product_details(prod_id, models)
        item_info["cf_score"] = round(float(score), 4)
        recommendations.append(item_info)

    return {
        "user_id": str(user_id),
        "recommendations": recommendations,
    }


# TESTING BLOCK (Runs only when you execute `python collaborative_recommender.py` directly)
if __name__ == "__main__":
    from model_loader import load_all_models

    print("Loading models to test collaborative_recommender.py...")
    loaded_models = load_all_models()

    sample_user_id = _get_sample_user_id(loaded_models["user_map"], loaded_models["user_history"])
    print(f"\nTesting Collaborative Filtering Recommendations for User ID: {sample_user_id}")

    result = get_collaborative_recommendations(sample_user_id, loaded_models, top_n=5)
    print("\n--- Collaborative Filtering Test Results ---")
    if "error" in result:
        print("Error:", result["error"])
    else:
        for rank, rec in enumerate(result["recommendations"], start=1):
            print(f"{rank}. ID: {rec['product_id']} | CF Score: {rec['cf_score']}")