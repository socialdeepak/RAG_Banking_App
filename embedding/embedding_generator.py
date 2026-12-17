from embedding.embedding_model import EmbeddingModel


class EmbeddingGenerator:
    @staticmethod
    def generate_embedding(text_chunk):
        return EmbeddingModel.generate_embedding(text_chunk)

    @staticmethod
    def generate_embeddings(text_chunks):
        return [EmbeddingModel.generate_embedding(chunk) for chunk in text_chunks]
