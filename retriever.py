"""Find the chunks most similar to a question using TF-IDF and cosine similarity."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def retrieve(question, chunks, top_k=4, min_score=0.05):
    if not question.strip() or not chunks:
        return []
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        chunk_vectors = vectorizer.fit_transform([c["text"] for c in chunks])
    except ValueError:  # the text contains only stop words or symbols
        return []
    scores = cosine_similarity(vectorizer.transform([question]), chunk_vectors)[0]
    best = scores.argsort()[::-1][:top_k]
    return [{**chunks[i], "score": round(float(scores[i]), 3)}
            for i in best if scores[i] >= min_score]
