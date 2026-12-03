import os
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "saved_models"))


class ModelStore:
    def __init__(self):
        self.loaded = False
        self.artifacts = {}

    def load_all(self):
        if self.loaded:
            return self.artifacts

        required_files = [
            "sentiment_model.pkl",
            "tfidf_vectorizer.pkl",
            "product_tfidf.pkl",
            "product_matrix.pkl",
            "train_products.pkl",
            "content_product_map.pkl",
            "knn_model.pkl",
            "user_item_sparse.pkl",
            "user_map.pkl",
            "product_map.pkl",
            "user_history.pkl",
            "cf_product_ids.pkl",
            "content_product_ids.pkl",
        ]

        missing = [
            f for f in required_files
            if not os.path.exists(os.path.join(MODEL_DIR, f))
        ]
        if missing:
            raise FileNotFoundError(
                f"Missing model files in {MODEL_DIR}: {missing}. Run ecommerce.ipynb first."
            )

        for filename in required_files:
            key = filename.replace(".pkl", "")
            self.artifacts[key] = joblib.load(os.path.join(MODEL_DIR, filename))

        train_products = self.artifacts["train_products"]
        self.artifacts["product_lookup"] = (
            train_products.drop_duplicates(subset="parent_asin")
            .set_index("parent_asin")
            .to_dict("index")
        )
        self.loaded = True
        print(f"[ModelStore] Loaded {len(required_files)} artifacts from {MODEL_DIR}")
        return self.artifacts


store = ModelStore()