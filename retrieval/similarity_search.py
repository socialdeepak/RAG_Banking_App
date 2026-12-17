import math


class SimilaritySearch:
    @staticmethod
    def cosine_similarity(left, right):
        if not left or not right or len(left) != len(right):
            return 0.0
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = math.sqrt(sum(a * a for a in left))
        right_norm = math.sqrt(sum(b * b for b in right))
        return dot / (left_norm * right_norm) if left_norm and right_norm else 0.0

    def search(self, query_embedding, documents, embeddings, k=4):
        scored = [(index, self.cosine_similarity(query_embedding, embedding))
                  for index, embedding in enumerate(embeddings)]
        scored.sort(key=lambda item: item[1], reverse=True)
        return [{"text": documents[index], "score": score}
                for index, score in scored[:max(0, k)]]