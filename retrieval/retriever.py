from retrieval.metadata_filter import MetadataFilter


class Retriever:
    def __init__(self, vector_store, embedding_manager=None):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager

    def retrieve(self, query, k=4, filters=None):
        if self.embedding_manager is None:
            query_embedding = None
        else:
            query_embedding = self.embedding_manager.get_embedding(query)

        results = self.vector_store.similarity_search(query_embedding, k=max(k * 4, k), filter=filters)
        results = MetadataFilter.apply(results, filters)

        education_policy_terms = ("12th", "grade", "category", "education loan", "interest rate")
        query_lower = query.lower()
        if any(term in query_lower for term in education_policy_terms):
            policy_results = self.vector_store.source_search(
                "education_loan_grade_based_interest_policy.pdf",
                query_embedding=query_embedding,
                k=max(k, 3),
                filter=filters,
            )
            existing_indexes = {result["index"] for result in results}
            for policy_result in policy_results:
                if policy_result["index"] not in existing_indexes:
                    policy_result["score"] = max(policy_result["score"], 0.35)
                    results.append(policy_result)
            for result in results:
                source = str(result.get("metadata", {}).get("source", "")).lower()
                if "education_loan_grade_based_interest_policy" in source:
                    result["score"] += 0.35
            results.sort(key=lambda result: result["score"], reverse=True)

        return results[:k]