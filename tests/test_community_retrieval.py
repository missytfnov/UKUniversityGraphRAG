import unittest
from copy import deepcopy
from src.retrieval import load_graph
from src.community_retrieval import detect_communities, retrieve_communities


class CommunityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = load_graph()
        cls.artifact = detect_communities(cls.graph)

    def test_partition_and_repeatability(self):
        before = deepcopy(self.graph)
        again = detect_communities(self.graph)
        members = [n for c in again["communities"] for n in c["node_ids"]]
        self.assertEqual(len(members), len(set(members)))
        self.assertEqual(set(members), set(self.graph["nodes"]))
        self.assertEqual(again, self.artifact)
        self.assertEqual(before, self.graph)

    def test_region_retrieval(self):
        result = retrieve_communities("Universities in Scotland", self.graph, self.artifact)
        self.assertTrue(result["communities"])
        self.assertIn("Scotland", result["communities"][0]["summary"])

    def test_unknown(self):
        self.assertEqual(retrieve_communities("Unknown place", self.graph, self.artifact)["communities"], [])

    def test_name_boundaries(self):
        self.assertEqual(retrieve_communities("XScotlandX", self.graph, self.artifact)["communities"], [])

    def test_stale_artifact(self):
        changed = deepcopy(self.graph)
        changed["nodes"].pop(next(iter(changed["nodes"])))
        with self.assertRaises(ValueError):
            retrieve_communities("Scotland", changed, self.artifact)


if __name__ == "__main__":
    unittest.main()
