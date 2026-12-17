from retrieval.similarity_search import SimilaritySearch
from retrieval.vector_store import VectorStore


def test_similarity_search():
    search = SimilaritySearch()
    results = search.search([1.0, 0.0], ["loan", "deposit"], [[1.0, 0.0], [0.0, 1.0]], k=1)
    assert results[0]["text"] == "loan"


def test_retriever_boosts_synthetic_education_policy():
    from embedding.embedding_manager import EmbeddingManager
    from retrieval.retriever import Retriever
    from retrieval.vector_store import VectorStore

    store = VectorStore()
    store.add(
        ["General education loan overview", "Synthetic 12th grade Category A 95 percent interest 8.90 percent"],
        embeddings=[[1.0, 0.0], [0.95, 0.05]],
        metadatas=[
            {"source": "education_loan_overview.pdf"},
            {"source": "raw/pdf/education_loan_grade_based_interest_policy.pdf", "synthetic": True},
        ],
    )
    retriever = Retriever(store, EmbeddingManager())
    results = retriever.retrieve("12th grade education loan interest category", k=1)
    assert results[0]["metadata"]["synthetic"] is True


def test_synthetic_education_policy_retrieval():
    from app import find_documents, load_file

    policy = next(
        path for path in find_documents()
        if path.name == "education_loan_grade_based_interest_policy.pdf"
    )
    text = load_file(policy)
    assert "12th-grade" in text
    assert "Category A" in text
    assert "8.90" in text


def test_vector_store_filter():
    store = VectorStore()
    store.add(["loan policy", "fee policy"], [[1.0, 0.0], [0.9, 0.1]], [{"source": "a"}, {"source": "b"}])
    results = store.similarity_search([1.0, 0.0], k=2, filter={"source": "a"})
    assert len(results) == 1
    assert results[0]["metadata"]["source"] == "a"


def test_retriever_adds_education_policy_when_not_in_initial_results():
    from embedding.embedding_manager import EmbeddingManager
    from retrieval.retriever import Retriever
    from retrieval.vector_store import VectorStore

    store = VectorStore()
    store.add(
        ["Unrelated synthetic customer profile"],
        embeddings=[[0.1, 0.9]],
        metadatas=[{"source": "SQLite:education_loans", "loan_type": "Education Loan"}],
    )
    store.add(
        ["Applicant must have passed or be appearing for 12th grade."],
        embeddings=[[0.9, 0.1]],
        metadatas=[{
            "source": "raw/pdf/education_loan_grade_based_interest_policy.pdf",
            "loan_type": "Education Loan",
        }],
    )

    retriever = Retriever(store, EmbeddingManager())
    results = retriever.retrieve(
        "education loan eligibility",
        k=3,
        filters={"loan_type": "Education Loan"},
    )

    assert any(
        "education_loan_grade_based_interest_policy.pdf" in result["metadata"]["source"]
        for result in results
    )