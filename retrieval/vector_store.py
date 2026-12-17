import math


class VectorStore:
    """Small in-memory vector store used as a dependency-free fallback."""

    def __init__(self):
        self.documents = []
        self.metadatas = []
        self.embeddings = []

    @staticmethod
    def _cosine(left, right):
        if not left or not right or len(left) != len(right):
            return 0.0
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = math.sqrt(sum(a * a for a in left))
        right_norm = math.sqrt(sum(b * b for b in right))
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return dot / (left_norm * right_norm)

    def add(self, documents, embeddings=None, metadatas=None):
        if isinstance(documents, str):
            documents = [documents]
        if embeddings is None:
            embeddings = []
        if metadatas is None:
            metadatas = [{} for _ in documents]

        for index, document in enumerate(documents):
            self.documents.append(document)
            self.metadatas.append(metadatas[index] if index < len(metadatas) else {})
            self.embeddings.append(embeddings[index] if index < len(embeddings) else None)

    def similarity_search(self, query_embedding, k=4, filter=None):
        candidates = []
        for index, (document, metadata, embedding) in enumerate(zip(self.documents, self.metadatas, self.embeddings)):
            if filter and any(metadata.get(key) != value for key, value in filter.items()):
                continue
            score = self._cosine(query_embedding, embedding) if embedding is not None else 0.0
            candidates.append({"text": document, "metadata": metadata, "score": score, "index": index})
        candidates.sort(key=lambda item: item["score"], reverse=True)
        return candidates[:max(0, k)]

    def clear(self):
        self.documents.clear()
        self.metadatas.clear()
        self.embeddings.clear()

    def source_search(self, source_fragment, query_embedding=None, k=4, filter=None):
        """Search all chunks whose source path contains a fragment."""
        candidates = []
        for index, (document, metadata, embedding) in enumerate(
            zip(self.documents, self.metadatas, self.embeddings)
        ):
            if source_fragment.lower() not in str(metadata.get("source", "")).lower():
                continue
            if filter and any(metadata.get(key) != value for key, value in filter.items()):
                continue
            score = self._cosine(query_embedding, embedding) if query_embedding is not None else 0.0
            candidates.append({
                "text": document,
                "metadata": metadata,
                "score": score,
                "index": index,
            })
        candidates.sort(key=lambda item: item["score"], reverse=True)
        return candidates[:max(0, k)]

    def __len__(self):
        return len(self.documents)