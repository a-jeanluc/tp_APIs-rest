import json
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from schoolapi.main import app
from schoolapi.routes import received_at


class TestAPI(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        database = patch("schoolapi.db.DATABASE", Path(tmp.name) / "test.db")
        database.start()
        self.addCleanup(database.stop)
        self.addCleanup(app.dependency_overrides.clear)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.data = json.loads(Path(__file__).with_name("student.json").read_text())
        response = self.client.post("/school", json={"nom": "EPSI"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["school_id"], 1)

    def test_schedule(self):
        response = self.client.post("/school/1/student", json=self.data)
        self.assertEqual(response.status_code, 201)
        self.client.post("/school", json={"nom": "Autre"})
        self.client.post("/school/2/student", json=self.data)
        for day, hour, minute, expected in [(7, 7, 59, 0), (7, 8, 0, 1),
                                             (7, 16, 59, 1), (7, 17, 0, 0),
                                             (12, 10, 0, 0), (14, 10, 0, 1)]:
            app.dependency_overrides[received_at] = lambda: datetime(2026, 12, day, hour, minute)
            for route, count in [("in", expected), ("out", 1 - expected)]:
                result = self.client.get("/school/1/" + route).json()
                self.assertEqual(result["nombre"], count)
                self.assertEqual([s["student_id"] for s in result["etudiants"]], [1] * count)

    def test_empty_and_unknown(self):
        for route in ["in", "out"]:
            self.assertEqual(self.client.get("/school/1/" + route).json(),
                             {"nombre": 0, "etudiants": []})
            self.assertEqual(self.client.get("/school/9/" + route).status_code, 404)
        self.assertEqual(self.client.post("/school/9/student", json=self.data).status_code, 404)

    def test_validation(self):
        self.assertEqual(self.client.post("/school", json={"nom": " "}).status_code, 422)
        for changes in [{"jour": "mardi"}, {"depart": "07:00"}, {"arrivee": None},
                        {"depart": "25:00"}]:
            slots = self.data["planning"]
            data = dict(self.data, planning=[dict(slots[0], **changes), *slots[1:]])
            self.assertEqual(self.client.post("/school/1/student", json=data).status_code, 422)
        self.data["planning"].pop()
        self.assertEqual(self.client.post("/school/1/student", json=self.data).status_code, 422)
