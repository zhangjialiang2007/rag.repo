"""端到端流水线测试：上传 → 切片 → 向量化 → 入库 → 三种检索。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.main import app
from app.services.vector_store import StoreError, delete_collection

COLLECTION = "e2e_pipeline"


class EndToEndTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        try:
            delete_collection(COLLECTION)
        except StoreError:
            pass

    @classmethod
    def tearDownClass(cls):
        try:
            delete_collection(COLLECTION)
        except StoreError:
            pass

    def test_pipeline(self):
        content = "苹果手机发布会\n\n新款手机支持快速检索。\n\n香蕉是一种常见的水果。"

        chunk_response = self.client.post(
            "/api/chunk",
            files={"file": ("demo.md", content.encode("utf-8"), "text/markdown")},
            data={
                "separators": '["\\n\\n"]',
                "chunk_size": "100",
                "overlap": "0",
                "overlap_ratio": "0",
            },
        )
        self.assertEqual(chunk_response.status_code, 200, chunk_response.text)
        chunks = chunk_response.json()["chunks"]
        self.assertGreaterEqual(len(chunks), 2)

        embed_response = self.client.post(
            "/api/embed",
            json={
                "chunks": chunks,
                "params": {"model": "bge-small-zh", "batch_size": 8, "normalize": True},
            },
        )
        self.assertEqual(embed_response.status_code, 200, embed_response.text)
        embedded = embed_response.json()
        self.assertEqual(embedded["dimension"], 512)
        self.assertEqual(embedded["total"], len(chunks))

        created = self.client.post("/api/collections", json={"name": COLLECTION})
        self.assertEqual(created.status_code, 200, created.text)

        records = [
            {
                "id": item["chunk_id"],
                "text": item["text"],
                "vector": item["vector"],
                "metadata": item["metadata"],
            }
            for item in embedded["vectors"]
        ]
        written = self.client.post(
            "/api/store/records",
            json={"collection": COLLECTION, "model": embedded["model"], "records": records},
        )
        self.assertEqual(written.status_code, 200, written.text)
        self.assertEqual(written.json()["written"], len(records))

        for mode in ("vector", "text", "hybrid"):
            response = self.client.post(
                "/api/retrieve",
                json={
                    "collection": COLLECTION,
                    "mode": mode,
                    "query": "苹果手机检索",
                    "model": "bge-small-zh",
                    "top_k": 3,
                },
            )
            self.assertEqual(response.status_code, 200, response.text)
            self.assertGreater(response.json()["total"], 0)
            self.assertIn("results", response.json())


if __name__ == "__main__":
    unittest.main()
