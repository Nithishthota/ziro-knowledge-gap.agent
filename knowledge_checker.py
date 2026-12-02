import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def check_knowledge_gaps(clustered, kb, use_transformer=False):
    title_col = next(c for c in kb.columns if str(c).strip().lower() in ["title", "article_title", "name"])
    content_col = next(c for c in kb.columns if str(c).strip().lower() in ["content", "body", "article_content", "text"])
    article_texts = (kb[title_col].fillna("").astype(str) + " " + kb[content_col].fillna("").astype(str)).tolist()
    question_groups = clustered.groupby("cluster")
    records = []

    if use_transformer:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        article_vectors = model.encode(article_texts, normalize_embeddings=True)
    else:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
        combined = article_texts + clustered["question"].astype(str).tolist()
        all_vectors = vectorizer.fit_transform(combined)
        article_vectors = all_vectors[:len(article_texts)]

    for cluster_id, group in question_groups:
        topic_text = " ".join(group["question"].astype(str).tolist())
        if use_transformer:
            qvec = model.encode([topic_text], normalize_embeddings=True)
            sims = cosine_similarity(qvec, article_vectors)[0]
        else:
            qvec = vectorizer.transform([topic_text])
            sims = cosine_similarity(qvec, article_vectors)[0]
        best_idx = int(sims.argmax()) if len(sims) else 0
        score = float(sims[best_idx]) if len(sims) else 0.0
        if score >= 0.35:
            status = "Likely covered"
        elif score >= 0.12:
            status = "Possibly incomplete"
        else:
            status = "Missing"
        records.append({
            "cluster": int(cluster_id),
            "cluster_topic": group["cluster_topic"].iloc[0],
            "frequency": int(len(group)),
            "gap_status": status,
            "best_article": str(kb.iloc[best_idx][title_col]) if len(kb) else "No articles",
            "similarity": round(score, 3),
            "example_questions": " | ".join(group["question"].astype(str).head(5).tolist()),
        })
    return pd.DataFrame(records)
