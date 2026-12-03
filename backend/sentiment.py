import re
import nltk
from bs4 import BeautifulSoup
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from model_loader import store

for res in ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]:
    nltk.download(res, quiet=True)

STOP_WORDS = set(stopwords.words("english")) - {"not", "no", "never"}
LEMMATIZER = WordNetLemmatizer()


def clean_and_preprocess(text: str) -> str:
    text = BeautifulSoup(str(text), "html.parser").get_text()
    text = text.lower()
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    tokens = word_tokenize(text)
    cleaned = [LEMMATIZER.lemmatize(w) for w in tokens if w not in STOP_WORDS]
    return " ".join(cleaned)


def predict_sentiment(text: str) -> dict:
    artifacts = store.load_all()
    model = artifacts["sentiment_model"]
    vectorizer = artifacts["tfidf_vectorizer"]

    cleaned = clean_and_preprocess(text)
    if not cleaned:
        return {
            "sentiment": "Neutral",
            "confidence": 0.0,
            "probabilities": {},
            "cleaned_text": "",
        }

    vec = vectorizer.transform([cleaned])
    label = str(model.predict(vec)[0])

    confidence = 0.0
    probabilities = {}
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(vec)[0]
        classes = [str(c) for c in model.classes_]
        probabilities = {cls: round(float(p), 4) for cls, p in zip(classes, probs)}
        confidence = round(float(max(probs)), 4)

    return {
        "sentiment": label,
        "confidence": confidence,
        "probabilities": probabilities,
        "cleaned_text": cleaned,
    }