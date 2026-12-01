"""向量库存储模块测试。"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.schemas import RecordIn
from app.services import vector_store


class StoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.name = "unit_test_collection"

    @classmethod
    def tearDownClass(cls):
        try:
            vector_store.delete_collection(cls.name)
        except vector_store.StoreError:
            pass

    def setUp(self):
        try:
            vector_store.delete_collection(self.name)
        except vector_store.StoreError:
            pass
        vector_store.create_collection(self.name)

    def test_write_and_read(self):
        record = RecordIn(id="r1", text="hello rag", vector=[0.1, 0.2], metadata={"source": "unit"})
        written = vector_store.write_records(self.name, "test-model", [record])
        self.assertEqual(written, 1)
        items = vector_store.get_records(self.name, ids=["r1"])
        self.assertEqual(items[0]["text"], "hello rag")
        self.assertEqual(items[0]["metadata"]["model"], "test-model")
        self.assertEqual(items[0]["metadata"]["dimension"], 2)

    def test_upsert_no_duplicate(self):
        first = RecordIn(id="r1", text="first", vector=[0.1, 0.2], metadata={})
        second = RecordIn(id="r1", text="updated", vector=[0.1, 0.2], metadata={})
        vector_store.write_records(self.name, "test-model", [first])
        vector_store.write_records(self.name, "test-model", [second])
        items = vector_store.get_records(self.name, ids=["r1"])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["text"], "updated")

    def test_metadata_filter(self):
        record = RecordIn(id="r2", text="filtered", vector=[0.1, 0.2], metadata={"source": "other"})
        vector_store.write_records(self.name, "test-model", [record])
        items = vector_store.get_records(self.name, where={"source": "other"})
        self.assertTrue(any(item["id"] == "r2" for item in items))

    def test_dimension_mismatch(self):
        baseline = RecordIn(id="base", text="base", vector=[0.1, 0.2], metadata={})
        vector_store.write_records(self.name, "test-model", [baseline])
        bad = RecordIn(id="r3", text="bad", vector=[0.1, 0.2, 0.3], metadata={})
        with self.assertRaises(vector_store.StoreError):
            vector_store.write_records(self.name, "test-model", [bad])


if __name__ == "__main__":
    unittest.main()
