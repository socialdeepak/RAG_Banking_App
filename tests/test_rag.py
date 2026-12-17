from database.db_connection import DatabaseConnection
from database.seed_synthetic_home_loans import seed_home_loans
from rag.source_citation import SourceCitation


def test_synthetic_home_loans_are_seeded(tmp_path):
    database_path = tmp_path / "test.db"
    count = seed_home_loans(database_path)
    database = DatabaseConnection(database_path)
    rows = database.execute(
        "SELECT customer_id FROM home_loans WHERE is_synthetic = 1",
        fetchall=True,
    )
    assert count["home_loans"] == 10
    assert count["vehicle_loans"] == 5
    assert count["education_loans"] == 5
    assert len(rows) == 10


def test_synthetic_vehicle_and_education_loans_are_seeded(tmp_path):
    database_path = tmp_path / "loan_types.db"
    counts = seed_home_loans(database_path)
    database = DatabaseConnection(database_path)

    vehicle_rows = database.execute(
        "SELECT customer_id FROM vehicle_loans WHERE is_synthetic = 1",
        fetchall=True,
    )
    education_rows = database.execute(
        "SELECT customer_id FROM education_loans WHERE is_synthetic = 1",
        fetchall=True,
    )

    assert counts["vehicle_loans"] == len(vehicle_rows) == 5
    assert counts["education_loans"] == len(education_rows) == 5


def test_source_citation_deduplicates_sources():
    results = [
        {"text": "A", "metadata": {"source": "policy.pdf"}},
        {"text": "B", "metadata": {"source": "policy.pdf"}},
        {"text": "C", "metadata": {"source": "faq.docx"}},
    ]
    assert SourceCitation.format(results) == ["policy.pdf", "faq.docx"]