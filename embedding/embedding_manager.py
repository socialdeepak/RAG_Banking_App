from embedding.embedding_generator import EmbeddingGenerator


class EmbeddingManager:
    def __init__(self, embedding_generator=None):
        self.embedding_generator = embedding_generator or EmbeddingGenerator

    def get_embedding(self, text_chunk):
        return self.embedding_generator.generate_embedding(text_chunk)

    def get_embeddings(self, text_chunks):
        if hasattr(self.embedding_generator, "generate_embeddings"):
            return self.embedding_generator.generate_embeddings(text_chunks)
        return [self.get_embedding(chunk) for chunk in text_chunks]