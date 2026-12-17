class TextSplitter:
    def __init__(self, chunk_size=1000):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        self.chunk_size = chunk_size

    def split_text(self, text):
        if not isinstance(text, str) or not text:
            return []
        return [text[index:index + self.chunk_size]
                for index in range(0, len(text), self.chunk_size)]