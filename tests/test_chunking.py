from chunking.recursive_chunker import RecursiveChunker
from chunking.semantic_chunker import SemanticChunker


def test_recursive_chunker_returns_overlap_chunks():
    chunks = RecursiveChunker(chunk_size=20, overlap=5).chunk_text("alpha beta gamma delta epsilon")
    assert chunks
    assert all(len(chunk) <= 20 for chunk in chunks)


def test_empty_chunker_input():
    assert RecursiveChunker().chunk_text("   ") == []


def test_semantic_chunker():
    chunks = SemanticChunker(chunk_size=30).chunk_text("First sentence. Second sentence.\n\nThird sentence.")
    assert chunks