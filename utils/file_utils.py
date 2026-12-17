from pathlib import Path


def ensure_directory(path):
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def list_files(directory, extensions=None):
    directory = Path(directory)
    if not directory.exists():
        return []
    extensions = {item.lower() if item.startswith(".") else f".{item.lower()}"
                  for item in extensions} if extensions else None
    return [path for path in directory.iterdir()
            if path.is_file() and (extensions is None or path.suffix.lower() in extensions)]