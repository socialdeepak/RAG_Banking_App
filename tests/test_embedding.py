from embedding.embedding_model import EmbeddingModel


def test_offline_embedding_is_normalized(monkeypatch):
    monkeypatch.setenv("EMBEDDING_PROVIDER", "hash")
    embedding = EmbeddingModel.generate_embedding("bank loan account")
    norm = sum(value * value for value in embedding) ** 0.5
    assert len(embedding) == 384
    assert abs(norm - 1.0) < 1e-6


def test_empty_embedding_is_rejected():
    try:
        EmbeddingModel.generate_embedding("  ")
    except ValueError:
        assert True
    else:
        assert False