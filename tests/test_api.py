
import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("TASKMATE_SECRET_KEY", "test-secret-key")

from app.web import app
import app.web as web


class TestTaskAPI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_data_file = web.DATA_FILE
        web.DATA_FILE = Path(self.temp_dir.name) / "tasks.json"

        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = "test-secret-key"

        self.client = app.test_client()

    def tearDown(self):
        web.DATA_FILE = self.original_data_file
        self.temp_dir.cleanup()

    def login(self):
        with self.client.session_transaction() as session:
            session["logged_in"] = True

    def test_api_memerlukan_login(self):
        response = self.client.get("/api/tasks")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.get_json()["error"],
            "Login diperlukan."
        )

    def test_mengambil_daftar_tugas(self):
        self.login()

        response = self.client.get("/api/tasks")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["tasks"], [])
        self.assertEqual(response.get_json()["total"], 0)

    def test_menolak_nama_tugas_kosong(self):
        self.login()

        response = self.client.post(
            "/api/tasks",
            json={"nama": ""}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.get_json()["error"],
            "Nama tugas tidak boleh kosong."
        )

    def test_menambahkan_tugas(self):
        self.login()

        response = self.client.post(
            "/api/tasks",
            json={"nama": "Belajar API"}
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.get_json()["task"]["nama"],
            "Belajar API"
        )

    def test_id_tugas_tidak_ditemukan(self):
        self.login()

        response = self.client.patch(
            "/api/tasks/999",
            json={"nama": "Tugas baru"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.get_json()["error"],
            "Tugas tidak ditemukan."
        )


if __name__ == "__main__":
    unittest.main()
