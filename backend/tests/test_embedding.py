"""向量化模块单元测试。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.schemas import EmbedParams
from app.services.embedding import EmbeddingError, embed_texts, list_models


class EmbeddingTest(unittest.TestCase):
    def test_registry(self):
        ids = [item["id"] for item in list_models()]
        self.assertIn("bge-small-zh", ids)
        self.assertIn("minilm-en", ids)
        self.assertIn("gemini-embedding-001", ids)
        self.assertIn("hf-bge-m3", ids)

    def test_unknown_model(self):
        with self.assertRaises(EmbeddingError) as ctx:
            embed_texts(["hello"], EmbedParams(model="not-exist"))
        self.assertIn("未知模型", str(ctx.exception))

    def test_remote_without_credentials(self):
        params = EmbedParams(model="gemini-embedding-001", api_key="")
        with self.assertRaises(EmbeddingError) as ctx:
            embed_texts(["hello"], params, api_key=None)
        self.assertIn("GEMINI_API_KEY", str(ctx.exception))

        params = EmbedParams(model="hf-bge-m3")
        with self.assertRaises(EmbeddingError) as ctx:
            embed_texts(["hello"], params, api_key=None)
        self.assertIn("HF_TOKEN", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
