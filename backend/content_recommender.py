import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


def get_product_details(product_id, models=None):
    """
    Fetches human-readable details (title, category, etc.) for a given product_id
    from train_products or product_map.
    """
    details = {"product_id": str(product_id)}
    if not models:
        return details

    product_map = models.get("product_map")
    train_products = models.get("train_products")

    if isinstance(product_map, dict) and product_id in product_map:
        mapped_val = product_map[product_id]
        if isinstance(mapped_val, dict):
            details.update(mapped_val)
            return details
        elif isinstance(mapped_val, str):
            details["title"] = mapped_val

    if isinstance(train_products, pd.DataFrame) and not train_products.empty:
        id_col = None
        for candidate in ["product_id", "asin", "item_id", "id", "ProductId"]:
            if candidate in train_products.columns:
                id_col = candidate
                break

        if id_col is not None:
            match = train_products[train_products[id_col] == product_id]
            if not match.empty:
                row = match.iloc[0].to_dict()
                for key, val in row.items():
                    if pd.notna(val):
                        details[key] = val.item() if hasattr(val, "item") else val

    return details


def get_content_recommendations(product_id, models, top_n=5):
    """
    Recommends top_n similar products using the precomputed cosine similarity matrix.
    """
    similarity_matrix = models["similarity_matrix"]
    content_product_ids = models["content_product_ids"]
    content_product_map = models["content_product_map"]

    idx = None
    if isinstance(content_product_map, dict):
        if product_id in content_product_map and isinstance(content_product_map[product_id], (int, np.integer)):
            idx = int(content_product_map[product_id])
        else:
            for k, v in content_product_map.items():
                if v == product_id and isinstance(k, (int, np.integer)):
                    idx = int(k)
                    break

    if idx is None:
        ids_list = list(content_product_ids)
        if product_id in ids_list:
            idx = ids_list.index(product_id)

    if idx is None:
        return {"error": f"Product ID '{product_id}' not found in content recommender."}

    sim_row = similarity_matrix[idx]
    if hasattr(sim_row, "toarray"):
        sim_row = sim_row.toarray().flatten()
    else:
        sim_row = np.asarray(sim_row).flatten()

    sorted_indices = np.argsort(sim_row)[::-1]

    recommendations = []
    for i in sorted_indices:
        if int(i) == idx:
            continue

        rec_product_id = content_product_ids[int(i)]
        score = round(float(sim_row[int(i)]), 4)

        item_info = get_product_details(rec_product_id, models)
        item_info["similarity_score"] = score
        recommendations.append(item_info)

        if len(recommendations) >= top_n:
            break

    return {
        "source_product_id": str(product_id),
        "recommendations": recommendations,
    }


def get_keyword_content_recommendations(interest_query, models, top_n=5):
    """
    Allows external / new users without history to enter free-text interests
    (e.g., 'kitchen curtain', 'coffee maker') and matches against product_tfidf.
    """
    product_tfidf = models.get("product_tfidf")
    content_product_ids = models.get("content_product_ids")
    vectorizer = models.get("product_tfidf_vectorizer") or models.get("tfidf_vectorizer")

    if not interest_query or not str(interest_query).strip():
        return {"error": "Empty interest query."}

    if product_tfidf is None or content_product_ids is None or vectorizer is None:
        return {"error": "TF-IDF resources unavailable for keyword search."}

    try:
        query_vec = vectorizer.transform([str(interest_query).strip()])
        if query_vec.shape[1] != product_tfidf.shape[1]:
            return {"error": "Vectorizer feature dimension mismatch with product_tfidf."}

        sim_scores = cosine_similarity(query_vec, product_tfidf).flatten()
        sorted_indices = np.argsort(sim_scores)[::-1]

        recommendations = []
        for i in sorted_indices[:top_n]:
            score = round(float(sim_scores[int(i)]), 4)
            if score <= 0:
                continue
            rec_product_id = content_product_ids[int(i)]
            item_info = get_product_details(rec_product_id, models)
            item_info["similarity_score"] = score
            recommendations.append(item_info)

        return {
            "interest_query": str(interest_query).strip(),
            "recommendations": recommendations,
        }
    except Exception as exc:
        return {"error": f"Keyword matching failed: {str(exc)}"}