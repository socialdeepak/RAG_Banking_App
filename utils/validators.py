from pathlib import Path


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".csv", ".txt"}


def validate_file_path(file_path):
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(str(path))
    if not path.is_file():
        raise ValueError("Path must point to a file")
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    return path