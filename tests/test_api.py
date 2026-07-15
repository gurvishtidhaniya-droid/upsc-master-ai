import unittest
from fastapi.testclient import TestClient
import os
import sys

# Add root folder to sys path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.main import app

class TestPlatformAPI(unittest.TestCase):
    
    def setUp(self):
        self.client = TestClient(app)

    def test_root_status(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "online")
        self.assertIn("version", data)

    def test_docs_url(self):
        response = self.client.get("/docs")
        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_rag_query(self):
        # Accessing RAG without token should yield 401 Unauthorized
        response = self.client.post("/api/v1/rag/query", json={"question": "What is federalism?"})
        self.assertEqual(response.status_code, 401)

if __name__ == "__main__":
    unittest.main()
