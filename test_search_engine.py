import math
import unittest
from pathlib import Path

from search_engine import SearchEngine, load_documents, tokenize

ROOT = Path(__file__).resolve().parent

def doc(doc_id, text):
    return {"id": doc_id, "text": text, "title": ""}

class SearchTests(unittest.TestCase):
    def setUp(self):
        self.engine = SearchEngine([doc("a", "common filler"), doc("b", "common rare rare"),
                                    doc("c", "common other filler")])

    def test_tokenizer(self):
        self.assertEqual(tokenize("The QUICK, common!"), ["quick", "common"])

    def test_hash_map_and_document_frequency(self):
        self.assertEqual(self.engine.postings["rare"], {"b": 2})
        self.assertAlmostEqual(self.engine.idf["common"], 1)
        self.assertAlmostEqual(self.engine.idf["rare"], 1 + math.log(4 / 2))

    def test_keyword_overlap_and_distinct_terms(self):
        results, candidates, visits = self.engine.search("common common rare", "keyword")
        self.assertEqual(results, [("b", 2), ("a", 1), ("c", 1)])
        self.assertEqual((candidates, visits), (3, 4))

    def test_cosine_with_hand_calculated_values(self):
        engine = SearchEngine([doc("a", "red red blue"), doc("b", "red green")])
        red = 1 + math.log(2)
        blue = 1 + math.log(3 / 2)
        expected = red / math.sqrt(red**2 + blue**2)
        results, _, _ = engine.search("red", "tfidf")
        self.assertEqual(results[0][0], "a")
        self.assertAlmostEqual(results[0][1], expected)

    def test_baseline_tie_tfidf_breaks(self):
        engine = SearchEngine([doc("a", "apple filler filler"), doc("b", "apple")])
        self.assertEqual(engine.search("apple", "keyword")[0][0][0], "a")
        self.assertEqual(engine.search("apple", "tfidf")[0][0][0], "b")

    def test_empty_or_unknown_query(self):
        for model in ("keyword", "tfidf"):
            self.assertEqual(self.engine.search("a zzzxyz", model), ([], 0, 0))
            self.assertEqual(self.engine.search("", model), ([], 0, 0))

    def test_top_k_does_not_change_candidate_count(self):
        rows, candidates, _ = self.engine.search("common", "tfidf", 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(candidates, 3)

    def test_bundled_dataset(self):
        docs = load_documents(ROOT / "data/documents.jsonl")
        self.assertGreaterEqual(len(docs), 100)
        self.assertTrue(all(d["title"] and d["text"] and d["url"].startswith("https://en.wikipedia.org/wiki/")
                            for d in docs))

if __name__ == "__main__":
    unittest.main()
