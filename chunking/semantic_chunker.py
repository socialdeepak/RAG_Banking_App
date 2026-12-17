import re


class SemanticChunker:
    """Chunk text by paragraphs and sentence boundaries."""

    def __init__(self, chunk_size=1000):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        self.chunk_size = chunk_size

    def chunk_text(self, text):
        if not isinstance(text, str) or not text.strip():
            return []

        paragraphs = re.split(r"\n\s*\n", text.strip())
        chunks = []
        current = ""

        for paragraph in paragraphs:
            sentences = re.split(r"(?<=[.!?])\s+", paragraph.strip())
            for sentence in sentences:
                candidate = f"{current} {sentence}".strip() if current else sentence
                if len(candidate) <= self.chunk_size:
                    current = candidate
                else:
                    if current:
                        chunks.append(current)
                    if len(sentence) <= self.chunk_size:
                        current = sentence
                    else:
                        chunks.extend(
                            sentence[index:index + self.chunk_size]
                            for index in range(0, len(sentence), self.chunk_size)
                        )
                        current = ""

        if current:
            chunks.append(current)
        return [chunk.strip() for chunk in chunks if chunk.strip()]