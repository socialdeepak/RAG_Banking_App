import math
import re


class HybridSearch:
    @staticmethod
    def keyword_score(query, text):
        query_terms = set(re.findall(r"\w+", query.lower()))
        if not query_terms:
            return 0.0
        text_terms = set(re.findall(r"\w+", text.lower()))
        intersection = query_terms & text_terms
        return len(intersection) / math.sqrt(len(query_terms) * max(len(text_terms), 1))

    def combine(self, vector_results, query, documents=None, vector_weight=0.7, keyword_weight=0.3):
        scored = []
        for result in vector_results:
            text = result.get("text", "")
            vector_score = result.get("score", 0.0)
            score = vector_weight * vector_score + keyword_weight * self.keyword_score(query, text)
            combined = dict(result)
            combined["score"] = score
            scored.append(combined)
        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored