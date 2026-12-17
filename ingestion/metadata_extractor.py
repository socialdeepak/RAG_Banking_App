from datetime import datetime, timezone
from pathlib import Path


class MetadataExtractor:
    @staticmethod
    def extract_metadata(file_path, file_type=None):
        path = Path(file_path)
        stat = path.stat() if path.exists() else None
        return {
            "source": path.name,
            "source_path": str(path),
            "file_type": (file_type or path.suffix.lower().lstrip(".")),
            "size_bytes": stat.st_size if stat else 0,
            "modified_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat() if stat else None,
        }