import re


def clean_text(text):
    """
    Cleans raw review text before sending it to the vectorizer.
    Converts to lowercase, removes HTML tags/special characters, and trims extra spaces.
    """
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r"<.*?>", " ", text)          # Remove HTML tags like <br />
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text) # Keep letters, numbers, and spaces
    text = re.sub(r"\s+", " ", text).strip()    # Collapse multiple spaces into one
    return text


def predict_sentiment(review_text, models):
    """
    Predicts whether a product review is Positive or Negative using the loaded
    TF-IDF vectorizer and Logistic Regression model.
    """
    # 1. Validate input
    if not review_text or not str(review_text).strip():
        return {"error": "Review text cannot be empty."}

    # 2. Retrieve the already-loaded model and vectorizer from the models dictionary
    sentiment_model = models["sentiment_model"]
    tfidf_vectorizer = models["tfidf_vectorizer"]

    # 3. Clean the text and convert it to TF-IDF numerical features
    cleaned = clean_text(review_text)
    text_features = tfidf_vectorizer.transform([cleaned])

    # 4. Predict the class (e.g., 1 or 0, or "positive"/"negative")
    raw_prediction = sentiment_model.predict(text_features)[0]

    # 5. Calculate confidence percentage using predict_proba (if supported)
    confidence = None
    if hasattr(sentiment_model, "predict_proba"):
        probabilities = sentiment_model.predict_proba(text_features)[0]
        confidence = round(float(max(probabilities)) * 100, 2)

    # 6. Normalize the label so the frontend always receives a clean string
    # Note: If your model uses 1 = Positive and 0 = Negative, this maps it cleanly.
    label_str = str(raw_prediction).lower()
    if label_str in ["1", "positive", "pos", "true"]:
        sentiment_label = "Positive"
    elif label_str in ["0", "negative", "neg", "false"]:
        sentiment_label = "Negative"
    else:
        sentiment_label = str(raw_prediction).capitalize()

    return {
        "review": review_text,
        "sentiment": sentiment_label,
        "raw_prediction": int(raw_prediction) if str(raw_prediction).isdigit() else str(raw_prediction),
        "confidence": confidence,
    }


# TESTING BLOCK (Runs only when you execute `python sentiment.py` directly)
if __name__ == "__main__":
    from model_loader import load_all_models

    print("Loading models to test sentiment.py...")
    loaded_models = load_all_models()

    sample_reviews = [
        "This blender works amazingly well! Super quiet and blends ice in seconds.",
        "Terrible quality. Stopped working after two days and customer service never replied.",
        "It is okay for the price, nothing extraordinary.",
    ]

    print("\n--- Sentiment Analysis Test Results ---")
    for review in sample_reviews:
        result = predict_sentiment(review, loaded_models)
        print(f"Review: {result['review']}")
        print(f"Result: {result['sentiment']} (Confidence: {result['confidence']}%)\n")