from retrieval.hybrid_search import HybridSearch


class Reranker:
    def __init__(self, query_weight=0.5):
        self.query_weight = query_weight

    def rerank(self, query, results):
        reranked = []
        for result in results:
            item = dict(result)
            item["rerank_score"] = (1 - self.query_weight) * item.get("score", 0.0)
            item["rerank_score"] += self.query_weight * HybridSearch.keyword_score(query, item.get("text", ""))
            reranked.append(item)
        reranked.sort(key=lambda item: item["rerank_score"], reverse=True)
        return reranked