import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from agent_assurance.webapp import create_app


class WebAppTests(unittest.TestCase):
    def test_health_and_run_persist(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            client = TestClient(create_app(root=root, db_path=root / "runs.sqlite3"))
            self.assertEqual(client.get("/api/v1/health").status_code, 200)
            response = client.post(
                "/api/v1/runs",
                json={
                    "name": "smoke test",
                    "approved": {"tools": [{"name": "read"}]},
                    "observed": {"tools": [{"name": "write"}]},
                },
            )
            self.assertEqual(response.status_code, 201)
            run_id = response.json()["id"]
            self.assertEqual(client.get(f"/api/v1/runs/{run_id}").json()["status"], "fail")
            self.assertEqual(len(client.get("/api/v1/runs").json()["items"]), 1)

    def test_invalid_manifest_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            client = TestClient(create_app(root=Path(directory), db_path=Path(directory) / "runs.sqlite3"))
            response = client.post("/api/v1/runs", json={"approved": {}, "observed": {}})
            self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
