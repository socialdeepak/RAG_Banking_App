from ingestion.document_loader import WordLoader


class DOCXLoader:
    load_docx = staticmethod(WordLoader.load_word)

    @staticmethod
    def load_docx(file_path):
        return WordLoader.load_word(file_path)