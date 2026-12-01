"""切片引擎单元测试（使用标准库 unittest）。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.schemas import ChunkParams
from app.services.chunker import chunk_text


class ChunkerTest(unittest.TestCase):
    def test_separator(self):
        chunks = chunk_text("A\n\nB\n\nC", ChunkParams(separators=["\n\n"], chunk_size=100))
        self.assertEqual([c.text for c in chunks], ["A", "B", "C"])

    def test_length(self):
        chunks = chunk_text("a" * 120, ChunkParams(separators=[], chunk_size=50))
        self.assertEqual([len(c.text) for c in chunks], [50, 50, 20])

    def test_overlap_chars(self):
        chunks = chunk_text("abcdefghij", ChunkParams(separators=[], chunk_size=6, overlap=2))
        self.assertEqual([c.text for c in chunks], ["abcdef", "efghij"])

    def test_zero_overlap(self):
        chunks = chunk_text("abcdefghij", ChunkParams(separators=[], chunk_size=6, overlap=0))
        self.assertEqual([c.text for c in chunks], ["abcdef", "ghij"])

    def test_overlap_ratio(self):
        chunks = chunk_text(
            "0123456789abcdef",
            ChunkParams(separators=[], chunk_size=10, overlap_ratio=0.2),
        )
        self.assertEqual([c.text for c in chunks], ["0123456789", "89abcdef"])

    def test_metadata(self):
        chunks = chunk_text("hello", ChunkParams(separators=[".", " "], chunk_size=10))
        self.assertEqual(chunks[0].metadata["separators"], [".", " "])
        self.assertEqual(chunks[0].metadata["chunk_size"], 10)


if __name__ == "__main__":
    unittest.main()
