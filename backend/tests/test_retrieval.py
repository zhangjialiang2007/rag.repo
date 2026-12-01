"""检索模块单元测试。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.schemas import RetrieveRequest
from app.services.retrieval import _bm25_scores, _fuse, _item, _text_search, _tokenize


class RetrievalTest(unittest.TestCase):
    def test_bm25_ranking(self):
        corpus = [_tokenize("苹果手机发布会"), _tokenize("香蕉水果"), _tokenize("苹果水果价格")]
        scores = _bm25_scores(corpus, _tokenize("苹果"))
        self.assertGreater(scores[0], scores[1])
        self.assertGreater(scores[2], scores[1])

    def test_text_threshold(self):
        request = RetrieveRequest(collection="test", mode="text", query="苹果", score_threshold=0.1)
        records = [
            {"id": "1", "text": "苹果手机发布会", "metadata": {}},
            {"id": "2", "text": "无关内容", "metadata": {}},
        ]
        items = _text_search(request, records)
        self.assertTrue(all(item["text_score"] >= 0.1 for item in items))

    def test_rrf_fusion(self):
        request = RetrieveRequest(collection="test", query="test", fusion="rrf", top_k=3)
        vector_items = [_item({"id": "1", "text": "a", "metadata": {}}, vector_score=0.9)]
        text_items = [
            _item({"id": "1", "text": "a", "metadata": {}}, text_score=5.0),
            _item({"id": "2", "text": "b", "metadata": {}}, text_score=3.0),
        ]
        results = _fuse(request, vector_items, text_items)
        self.assertEqual(results[0]["id"], "1")
        self.assertIn("vector_score", results[0])
        self.assertIn("text_score", results[0])
        self.assertIn("fused_score", results[0])

    def test_weighted_fusion(self):
        request = RetrieveRequest(
            collection="test", query="test", fusion="weighted", vector_weight=0.8, text_weight=0.2, top_k=2
        )
        vector_items = [_item({"id": "1", "text": "a", "metadata": {}}, vector_score=0.9)]
        text_items = [_item({"id": "2", "text": "b", "metadata": {}}, text_score=1.0)]
        results = _fuse(request, vector_items, text_items)
        self.assertEqual(results[0]["id"], "1")
        self.assertAlmostEqual(results[0]["fused_score"], 0.8)


if __name__ == "__main__":
    unittest.main()
