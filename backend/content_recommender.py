import numpy as np
import pandas as pd


def get_product_details(product_id, models):
    """
    Fetches human-readable details (title, category, etc.) for a given product_id
    from train_products or product_map.
    """
    product_map = models.get("product_map")
    train_products = models.get("train_products")

    details = {"product_id": str(product_id)}

    # 1. Check if product_map is a dictionary containing metadata
    if isinstance(product_map, dict) and product_id in product_map:
        mapped_val = product_map[product_id]
        if isinstance(mapped_val, dict):
            details.update(mapped_val)
            return details
        elif isinstance(mapped_val, str):
            details["title"] = mapped_val

    # 2. Look up additional columns in train_products DataFrame (if it is a DataFrame)
    if isinstance(train_products, pd.DataFrame) and not train_products.empty:
        # Find whichever column holds the product ID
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
                    # Convert numpy/pandas values to standard Python types for JSON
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

    # 1. Find the row index of product_id in the similarity matrix
    idx = None
    if isinstance(content_product_map, dict):
        # Case A: {product_id: index}
        if product_id in content_product_map and isinstance(content_product_map[product_id], (int, np.integer)):
            idx = int(content_product_map[product_id])
        else:
            # Case B: {index: product_id}
            for k, v in content_product_map.items():
                if v == product_id and isinstance(k, (int, np.integer)):
                    idx = int(k)
                    break

    # Fallback: search directly inside content_product_ids list/array
    if idx is None:
        ids_list = list(content_product_ids)
        if product_id in ids_list:
            idx = ids_list.index(product_id)

    if idx is None:
        return {"error": f"Product ID '{product_id}' not found in content recommender."}

    # 2. Extract the similarity row for this product
    sim_row = similarity_matrix[idx]
    # Handle sparse matrix row if similarity_matrix was saved as scipy sparse
    if hasattr(sim_row, "toarray"):
        sim_row = sim_row.toarray().flatten()
    else:
        sim_row = np.asarray(sim_row).flatten()

    # 3. Sort indices from highest similarity to lowest
    # argsort() sorts ascending, so [::-1] reverses it to descending
    sorted_indices = np.argsort(sim_row)[::-1]

    recommendations = []
    for i in sorted_indices:
        # Skip the product itself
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


# TESTING BLOCK (Runs only when you execute `python content_recommender.py` directly)
if __name__ == "__main__":
    from model_loader import load_all_models

    print("Loading models to test content_recommender.py...")
    loaded_models = load_all_models()

    # Pick the very first product ID from content_product_ids as a real test input
    sample_product_id = list(loaded_models["content_product_ids"])[0]
    print(f"\nTesting Content-Based Recommendations for Product ID: {sample_product_id}")

    result = get_content_recommendations(sample_product_id, loaded_models, top_n=5)
    print("\n--- Content-Based Recommendation Test Results ---")
    if "error" in result:
        print("Error:", result["error"])
    else:
        for rank, rec in enumerate(result["recommendations"], start=1):
            title = rec.get("title") or rec.get("product_name") or rec.get("name") or "No title column"
            print(f"{rank}. ID: {rec['product_id']} | Score: {rec['similarity_score']} | Info: {title}")


# Inside backend/content_recommender.py (and hybrid_recommender.py / main.py)
from model_loader import get_product_details

def format_recommendations(asin_score_pairs):
    results = []
    for asin, score in asin_score_pairs:
        item = get_product_details(asin)
        item["similarity"] = round(float(score), 3)
        results.append(item)
    return results
