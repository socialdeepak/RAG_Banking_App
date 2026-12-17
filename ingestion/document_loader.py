from pathlib import Path


class WordLoader:
    @staticmethod
    def load_word(file_path):
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(str(path))

        try:
            from docx import Document
        except ImportError as exc:
            raise RuntimeError("python-docx is required to load DOCX files") from exc

        document = Document(str(path))
        paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs if paragraph.text.strip()]
        for table in document.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text.strip() for cell in row.cells))
        return [{"paragraph": index + 1, "text": text}
                for index, text in enumerate(paragraphs)]