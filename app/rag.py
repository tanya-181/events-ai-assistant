"""Retrieval layer. ONE separate index per event = data isolation by design.

search() only ever touches the index of the event_id passed in by the
application code. The LLM never chooses which index is used.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .config import EVENTS, SIMILARITY_THRESHOLD


class EventIndex:
    def __init__(self, event_id: str, path: str):
        self.event_id = event_id
        with open(path, encoding="utf-8") as f:
            self.chunks = [line.strip() for line in f if line.strip()]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(self.chunks)

    def search(self, query: str, k: int = 2):
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        ranked = sorted(zip(self.chunks, scores), key=lambda x: x[1], reverse=True)
        return [(c, float(s)) for c, s in ranked[:k] if s >= SIMILARITY_THRESHOLD]


class RAGStore:
    def __init__(self):
        self._indexes = {eid: EventIndex(eid, e["file"]) for eid, e in EVENTS.items()}

    def search(self, event_id: str, query: str, k: int = 2):
        return self._indexes[event_id].search(query, k)
