from csv import DictWriter

from ingestion.csv_loader import CSVLoader


def test_csv_loader(tmp_path):
    path = tmp_path / "loans.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = DictWriter(file, fieldnames=["loan_id", "status"])
        writer.writeheader()
        writer.writerow({"loan_id": "L1", "status": "active"})

    rows = CSVLoader.load_csv(path)
    assert rows == [{"loan_id": "L1", "status": "active"}]