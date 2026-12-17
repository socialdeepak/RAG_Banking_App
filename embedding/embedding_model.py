import hashlib
import json
import os
from urllib.request import Request, urlopen


class EmbeddingModel:
    embeddingmodel = "text-embedding-3-small"

    @staticmethod
    def provider():
        configured = os.getenv("EMBEDDING_PROVIDER", "auto").lower()
        if configured != "auto":
            return configured
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        if os.getenv("OLLAMA_EMBEDDING_MODEL"):
            return "ollama"
        return "hash"

    @staticmethod
    def _fallback_embedding(text_chunk, dimensions=384):
        """Deterministic feature-hash vectors for offline demos, not semantic embeddings."""
        vector = [0.0] * dimensions
        for token in text_chunk.lower().split():
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "little") % dimensions
            sign = 1.0 if digest[2] % 2 else -1.0
            vector[index] += sign
        norm = sum(value * value for value in vector) ** 0.5
        return [value / norm for value in vector] if norm else vector

    @staticmethod
    def generate_embeddings(text_chunks):
        texts = list(text_chunks)
        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise ValueError("all text chunks must be non-empty strings")
        if not texts:
            return []

        provider = EmbeddingModel.provider()
        if provider == "hash":
            return [EmbeddingModel._fallback_embedding(text) for text in texts]

        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise RuntimeError("EMBEDDING_PROVIDER=openai requires OPENAI_API_KEY")
            from openai import OpenAI

            model = os.getenv("OPENAI_EMBEDDING_MODEL", EmbeddingModel.embeddingmodel)
            client = OpenAI(api_key=api_key)
            vectors = []
            for start in range(0, len(texts), 64):
                response = client.embeddings.create(input=texts[start:start + 64], model=model)
                vectors.extend(item.embedding for item in sorted(response.data, key=lambda item: item.index))
            return vectors

        if provider == "ollama":
            model = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
            base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
            api_key = os.getenv("OLLAMA_API_KEY", "").strip()
            vectors = []
            for start in range(0, len(texts), 32):
                payload = json.dumps({"model": model, "input": texts[start:start + 32]}).encode("utf-8")
                headers = {"Content-Type": "application/json"}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                request = Request(
                    f"{base_url}/api/embed", data=payload,
                    headers=headers, method="POST",
                )
                with urlopen(request, timeout=120) as response:
                    result = json.loads(response.read().decode("utf-8"))
                vectors.extend(result.get("embeddings", []))
            if len(vectors) != len(texts):
                raise RuntimeError("Ollama returned an unexpected number of embeddings")
            return vectors

        raise ValueError("EMBEDDING_PROVIDER must be auto, openai, ollama, or hash")

    @staticmethod
    def generate_embedding(text_chunk):
        return EmbeddingModel.generate_embeddings([text_chunk])[0]
