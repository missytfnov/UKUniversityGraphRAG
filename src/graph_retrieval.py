from collections import defaultdict
from pathlib import Path
import json
import re
from src.retrieval import load_graph

class GraphRetriever:
    """Read-only retrieval over the existing university-region graph."""
    def __init__(self, graph=None):
        self.graph = load_graph() if graph is None else graph
        self.nodes = self.graph["nodes"]
        self.links = defaultdict(list)
        for edge in self.graph["edges"]:
            source, target = edge["source"], edge["target"]
            if source not in self.nodes or target not in self.nodes:
                raise ValueError("Graph contains an edge with a missing endpoint")
            if edge["relation"].casefold() == "located_in":
                self.links[source].append(edge)
                self.links[target].append(edge)

    def _mentions(self, question, node_type):
        return [key for key, node in self.nodes.items()
                if node["type"] == node_type and re.search(
                    r"(?<!\w)" + re.escape(node["name"]) + r"(?!\w)",
                    question, re.IGNORECASE)]

    def retrieve(self, question, limit=10):
        """Return graph evidence for named universities, regions and rankings."""
        if not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")
        universities = self._mentions(question, "University")
        regions = self._mentions(question, "Region")
        q = question.casefold()
        rank_requested = bool(re.search(r"\b(rank|ranking|ranked|peringkat|top)\b", q))
        metric = None
        if rank_requested:
            metric = "World_rank" if any(t in q for t in ("world", "global", "dunia")) else "UK_rank"
        if not universities and not regions and not metric:
            return {"nodes": {}, "edges": [], "total_matches": 0,
                    "truncated": False, "message": "No supported entity or ranking found."}
        candidates = universities or [key for key, n in self.nodes.items()
                                       if n["type"] == "University"]
        matches = []
        for key in candidates:
            edges = [e for e in self.links[key] if e["source"] == key]
            if regions and not any(e["target"] in regions for e in edges):
                continue
            if metric and self.nodes[key].get("typed", {}).get(metric) is None:
                continue
            matches.append(key)
        if metric:
            matches.sort(key=lambda k: (self.nodes[k]["typed"][metric], self.nodes[k]["name"]))
        else:
            matches.sort(key=lambda k: self.nodes[k]["name"])
        total = len(matches)
        top = re.search(r"\btop\s+(\d+)\b", q)
        if top:
            limit = min(limit, int(top.group(1)))
        selected = matches[:limit]
        nodes = {key: self.nodes[key] for key in selected}
        edges = []
        for key in selected:
            for edge in self.links[key]:
                if edge["source"] == key and (not regions or edge["target"] in regions):
                    edges.append(dict(edge))
                    nodes[edge["target"]] = self.nodes[edge["target"]]
        return {"nodes": nodes, "edges": edges, "total_matches": total,
                "truncated": total > limit, "ranking": metric}

    @staticmethod
    def format_context(result):
        lines = []
        for node in result["nodes"].values():
            lines.append(f'{node["type"]}: {node["name"]}')
            if node["type"] == "University":
                for field, value in node.get("properties", {}).items():
                    if field != "University_name" and value is not None:
                        lines.append(f"  {field}: {value}")
        for edge in result["edges"]:
            source = result["nodes"][edge["source"]]["name"]
            target = result["nodes"][edge["target"]]["name"]
            lines.append(f'{source} --{edge["relation"]}--> {target}')
        return "\n".join(lines)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Retrieve evidence from the saved graph")
    parser.add_argument("question")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    retriever = GraphRetriever()
    result = retriever.retrieve(args.question, args.limit)
    print(retriever.format_context(result) or result.get("message", "No matches."))
    print(f'Matches: {result["total_matches"]}; truncated: {result["truncated"]}')
