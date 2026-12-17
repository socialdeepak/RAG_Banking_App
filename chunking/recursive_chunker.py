class RecursiveChunker:
    """Split text on paragraph, sentence, or word boundaries."""

    def __init__(self, chunk_size=1000, overlap=200):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be between 0 and chunk_size - 1")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def set_overlap(self, overlap):
        if overlap < 0 or overlap >= self.chunk_size:
            raise ValueError("overlap must be between 0 and chunk_size - 1")
        self.overlap = overlap

    def chunk_text(self, text):
        if not isinstance(text, str) or not text.strip():
            return []

        text = text.strip()
        if len(text) <= self.chunk_size:
            return [text]

        pieces = [text]
        for separator in ("\n\n", "\n", ". ", " "):
            expanded = []
            for piece in pieces:
                if len(piece) <= self.chunk_size:
                    expanded.append(piece)
                else:
                    expanded.extend(part.strip() for part in piece.split(separator) if part.strip())
            pieces = expanded

        chunks = []
        current = ""
        for piece in pieces:
            candidate = f"{current} {piece}".strip() if current else piece
            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                if len(piece) <= self.chunk_size:
                    current = piece
                else:
                    step = max(1, self.chunk_size - self.overlap)
                    chunks.extend(piece[start:start + self.chunk_size]
                                  for start in range(0, len(piece), step))
                    current = ""

        if current:
            chunks.append(current)
        return [chunk.strip() for chunk in chunks if chunk.strip()] 