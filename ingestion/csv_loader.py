import csv
from pathlib import Path


class CSVLoader:
    @staticmethod
    def load_csv(file_path):
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(str(path))
        with path.open("r", newline="", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            return [dict(row) for row in reader]

    @staticmethod
    def to_text(file_path):
        rows = CSVLoader.load_csv(file_path)
        return "\n".join(" | ".join(f"{key}: {value}" for key, value in row.items())
                         for row in rows)
