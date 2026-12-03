import os
import pickle
import joblib

# 1. FINDING THE SAVED_MODELS FOLDER AUTOMATICALLY
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "saved_models")


# 2. HELPER FUNCTION TO LOAD A SINGLE FILE (Supports both joblib and pickle)
def load_file(filename):
    """Loads a saved model or data file from the saved_models folder."""
    file_path = os.path.join(MODELS_DIR, filename)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Could not find file: {file_path}")

    try:
        return joblib.load(file_path)
    except Exception:
        with open(file_path, "rb") as file:
            return pickle.load(file)


# 3. LOADING ALL YOUR 13 SAVED MODELS & DATA INTO A DICTIONARY
def load_all_models():
    """Loads all trained models, matrices, and mappings into a single dictionary."""
    print("Loading trained ML models into memory (similarity_matrix is ~8.7 GB, please wait)...")

    models = {
        # Sentiment Analysis
        "sentiment_model": load_file("sentiment_model.pkl"),
        "tfidf_vectorizer": load_file("tfidf_vectorizer.pkl"),

        # Content-Based Recommendation
        "product_tfidf": load_file("product_tfidf.pkl"),
        "similarity_matrix": load_file("similarity_matrix.pkl"),
        "content_product_ids": load_file("content_product_ids.pkl"),
        "content_product_map": load_file("content_product_map.pkl"),

        # Collaborative Filtering (KNN)
        "knn_model": load_file("knn_model.pkl"),
        "user_item_sparse": load_file("user_item_sparse.pkl"),
        "cf_product_ids": load_file("cf_product_ids.pkl"),
        "user_map": load_file("user_map.pkl"),
        "user_history": load_file("user_history.pkl"),

        # Shared Product Metadata & Mappings
        "product_map": load_file("product_map.pkl"),
        "train_products": load_file("train_products.pkl"),
    }

    print("All 13 models and data files loaded successfully!")
    return models


if __name__ == "__main__":
    print(f"Looking for models in: {MODELS_DIR}")
    try:
        loaded_models = load_all_models()
        print("Loaded keys:", list(loaded_models.keys()))
    except Exception as error:
        print(f"Error loading models: {error}")



# Add this inside backend/model_loader.py
import pandas as pd
import os

# Adjust path if your dataset is inside ../saved_models or root
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "Home_and_Kitchen.csv")

def load_product_metadata():
    df = pd.read_csv(DATA_PATH)
    # Drop duplicate ASINs so lookup is fast O(1)
    df = df.drop_duplicates(subset=["asin"]).fillna("")
    
    metadata = {}
    for _, row in df.iterrows():
        asin = str(row["asin"]).strip()
        metadata[asin] = {
            "product_id": asin,
            "title": row.get("title") or row.get("product_title") or f"Catalog Item ({asin})",
            "brand": row.get("brand", "Home & Kitchen"),
            "category": row.get("category") or row.get("main_cat", "General"),
            "price": row.get("price", ""),
            "image_url": row.get("imageURLHighRes") or row.get("imUrl") or row.get("image", "")
        }
    return metadata

PRODUCT_METADATA = load_product_metadata()

def get_product_details(asin: str):
    asin = str(asin).strip()
    return PRODUCT_METADATA.get(asin, {
        "product_id": asin,
        "title": f"Catalog Item ({asin})",
        "brand": "Unknown",
        "category": "Home & Kitchen",
        "price": "",
        "image_url": ""
    })