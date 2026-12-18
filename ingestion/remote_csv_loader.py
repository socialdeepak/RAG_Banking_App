import csv
import io
import shutil
import subprocess
import time


class RemoteCSVLoader:
    FRAUD_CSV_URL = (
        "https://raw.githubusercontent.com/mohan13krishna/"
        "Credit-Card-Fraud-Detection-with-Drift-2026/main/"
        "credit_card_fraud_drift_2026.csv"
    )

    @staticmethod
    def is_stale(last_loaded_at, ttl_seconds, now=None):
        if last_loaded_at is None:
            return True
        now = time.time() if now is None else now
        return now - float(last_loaded_at) >= max(1, float(ttl_seconds))

    @staticmethod
    def load_via_curl(url=None, timeout=180):
        url = url or RemoteCSVLoader.FRAUD_CSV_URL
        curl = shutil.which("curl") or shutil.which("curl.exe")
        if not curl:
            raise RuntimeError("curl is required to load the remote fraud dataset")

        try:
            result = subprocess.run(
                [curl, "-L", "--fail", "--silent", "--show-error", url],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=True,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("Timed out while downloading the remote fraud dataset") from exc
        except subprocess.CalledProcessError as exc:
            message = exc.stderr.strip() or "curl failed to download the remote fraud dataset"
            raise RuntimeError(message) from exc

        if not result.stdout.strip():
            raise RuntimeError("The remote fraud dataset returned no CSV data")

        reader = csv.DictReader(io.StringIO(result.stdout))
        required = {"customer_id", "card_id", "is_fraud", "fraud_type", "transaction_datetime"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise RuntimeError(
                "The remote fraud dataset is missing required columns: "
                + ", ".join(sorted(missing))
            )
        return [dict(row) for row in reader]
