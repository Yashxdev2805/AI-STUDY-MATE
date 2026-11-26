from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TfidfRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vectorizer = None
        self.matrix = None
        if chunks:
            corpus = [c["text"] for c in chunks]
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
                max_features=50000,
                sublinear_tf=True
            )
            self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query, top_k=5):
        if not self.chunks or self.matrix is None:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).ravel()
        ranked = scores.argsort()[::-1]
        results = []
        for idx in ranked:
            if scores[idx] <= 0:
                continue
            item = dict(self.chunks[idx])
            item["score"] = float(scores[idx])
            results.append(item)
            if len(results) >= top_k:
                break
        return results
