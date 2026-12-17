
from pathlib import Path


class PDFLoader:
    @staticmethod
    def load_pdf(file_path):
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(str(path))

        try:
            import pymupdf
        except ImportError as exc:
            raise RuntimeError("PyMuPDF is required to load PDF files") from exc

        pages = []
        with pymupdf.open(path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append({"page": page_number, "text": text})
        return pages

    