import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

def _transform(texts, use_transformer):
    if use_transformer:
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
            return model.encode(texts, normalize_embeddings=True), "Sentence Transformers"
        except Exception as exc:
            raise RuntimeError("Sentence Transformers could not load. Turn off the optional checkbox and use lightweight TF-IDF mode. Details: " + str(exc))
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1, max_features=5000)
    return vectorizer.fit_transform(texts), "TF-IDF"

def cluster_questions(problems, n_clusters, use_transformer=False):
    result = problems.copy()
    texts = result["question"].astype(str).tolist()
    if len(texts) < 2:
        result["cluster"] = 0
        result["cluster_topic"] = texts
        return result
    vectors, mode = _transform(texts, use_transformer)
    k = max(2, min(int(n_clusters), len(texts)))
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(vectors)
    result["cluster"] = labels
    topics = {}
    for label in sorted(set(labels)):
        group = result[result["cluster"] == label]["question"].tolist()
        topics[label] = group[0][:70] + ("..." if len(group[0]) > 70 else "")
    result["cluster_topic"] = result["cluster"].map(topics)
    result["embedding_mode"] = mode
    return result
