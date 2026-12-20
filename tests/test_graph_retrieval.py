import unittest
from copy import deepcopy
from src.graph_retrieval import GraphRetriever
from src.retrieval import load_graph

class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.graph = load_graph()
        self.before = deepcopy(self.graph)
        self.r = GraphRetriever(self.graph)

    def tearDown(self):
        self.assertEqual(self.graph, self.before)

    def test_named_university(self):
        result = self.r.retrieve("Where is University of Oxford?")
        self.assertTrue(result["edges"])
        self.assertIn("South East England", self.r.format_context(result))

    def test_region_ranking(self):
        result = self.r.retrieve("Top 3 universities in Scotland by UK rank")
        universities = [n for n in result["nodes"].values() if n["type"] == "University"]
        self.assertEqual(len(universities), 3)
        ranks = [n["typed"]["UK_rank"] for n in universities]
        self.assertEqual(ranks, sorted(ranks))
        self.assertTrue(all(self.graph["nodes"][e["target"]]["name"] == "Scotland"
                            for e in result["edges"]))

    def test_unknown(self):
        self.assertEqual(self.r.retrieve("Unknown institution")["nodes"], {})

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            self.r.retrieve("University of Oxford", limit=0)

if __name__ == "__main__":
    unittest.main()
