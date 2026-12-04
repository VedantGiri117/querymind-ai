import unittest
from unittest.mock import patch

from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

SAMPLE_SCHEMA = {
    "schema": "retail",
    "tables": [
        {
            "name": "customers",
            "columns": [
                {
                    "name": "customer_id",
                    "type": "INTEGER",
                    "nullable": False,
                }
            ],
            "primary_key": ["customer_id"],
            "foreign_keys": [],
        }
    ],
}


class TestSchemaAPI(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    @patch("app.api.schema.extract_schema")
    def test_schema_success(self, mock_extract):
        mock_extract.return_value = SAMPLE_SCHEMA

        response = self.client.get("/schema")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), SAMPLE_SCHEMA)

        mock_extract.assert_called_once()

    @patch("app.api.schema.extract_schema")
    def test_schema_database_failure(self, mock_extract):
        mock_extract.side_effect = SQLAlchemyError("Database unavailable")

        response = self.client.get("/schema")

        self.assertEqual(response.status_code, 503)

        self.assertEqual(
            response.json()["detail"],
            "Database schema is temporarily unavailable.",
        )

    @patch("app.api.schema.extract_schema")
    def test_schema_cors(self, mock_extract):
        mock_extract.return_value = SAMPLE_SCHEMA

        response = self.client.get(
            "/schema",
            headers={
                "Origin": "http://127.0.0.1:5173",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.headers.get("access-control-allow-origin"),
            "http://127.0.0.1:5173",
        )


if __name__ == "__main__":
    unittest.main()
