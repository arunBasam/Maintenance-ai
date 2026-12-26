"""Offline tests: the model and vector store are faked, so no API key is needed."""
import tempfile
import unittest
from pathlib import Path

from task1.agent import classify, process
from task4.rag import NOT_FOUND, answer, chunk_documents


def fake(reply):
    return lambda *a, **k: reply


class Store:
    def __init__(self, distance):
        self.distance = distance

    def query(self, **_):
        return {"ids": [["a#0"]], "documents": [["text"]], "distances": [[self.distance]]}


GOOD = '{"category":"Mechanical","priority":"Low","reason":"x"}'


class Tests(unittest.TestCase):
    def test_saves_result(self):
        with tempfile.TemporaryDirectory() as d:
            row = process("Belt is worn", fake(GOOD), str(Path(d) / "t.db"))
        self.assertEqual((row["id"], row["category"]), (1, "Mechanical"))

    def test_invalid_output_falls_back(self):
        self.assertEqual(classify("hm", fake('{"category":"Magic"}')).category, "Unknown")

    def test_safety_override(self):
        self.assertEqual(classify("Motor is sparking", fake(GOOD)).priority, "High")

    def test_chunking(self):
        self.assertEqual(len(chunk_documents()), 9)

    def test_irrelevant_query_skips_model(self):
        def boom(*_):
            raise AssertionError("model should not be called")
        self.assertEqual(answer(Store(0.9), "q", boom)["answer"], NOT_FOUND)

    def test_relevant_query(self):
        self.assertEqual(answer(Store(0.2), "q", fake("ok [a#0]"))["used"], ["a#0"])


if __name__ == "__main__":
    unittest.main()
