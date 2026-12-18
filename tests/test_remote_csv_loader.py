from ingestion.remote_csv_loader import RemoteCSVLoader


def test_remote_csv_schema_columns(monkeypatch):
    csv_text = (
        "transaction_id,customer_id,card_id,transaction_datetime,"
        "is_fraud,fraud_type\n"
        "TX1,CU00000001,CA000000001,2026-01-01 00:00:00,1,Card Not Present\n"
    )
    result = type("Result", (), {"stdout": csv_text, "stderr": ""})()

    monkeypatch.setattr(
        "ingestion.remote_csv_loader.subprocess.run",
        lambda *args, **kwargs: result,
    )
    monkeypatch.setattr(
        "ingestion.remote_csv_loader.shutil.which",
        lambda name: "curl.exe",
    )

    rows = RemoteCSVLoader.load_via_curl("https://example.test/fraud.csv")
    assert rows[0]["customer_id"] == "CU00000001"
    assert rows[0]["is_fraud"] == "1"


def test_remote_csv_refresh_is_stale():
    assert RemoteCSVLoader.is_stale(None, 3600, now=1000)
    assert RemoteCSVLoader.is_stale(100, 3600, now=3701)
    assert not RemoteCSVLoader.is_stale(100, 3600, now=3699)
