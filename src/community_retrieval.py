"""Louvain communities and summary retrieval over the existing graph."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import re

from src.retrieval import load_graph

DEFAULT_COMMUNITIES = Path(__file__).resolve().parents[1] / "data" / "university_communities.json"


def graph_fingerprint(graph):
    data = json.dumps(graph, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def detect_communities(graph, seed=42, resolution=1.0):
    """Build an undirected projection and run NetworkX Louvain."""
    import networkx as nx

    if resolution <= 0:
        raise ValueError("resolution must be positive")
    nodes = graph["nodes"]
    projection = nx.Graph()
    projection.add_nodes_from(sorted(nodes))
    for edge in sorted(graph["edges"], key=lambda e: (e["source"], e["target"])):
        if edge["source"] not in nodes or edge["target"] not in nodes:
            raise ValueError("An edge references a missing node")
        projection.add_edge(edge["source"], edge["target"])
    if projection.number_of_edges():
        groups = nx.community.louvain_communities(
            projection, seed=seed, resolution=resolution
        )
        modularity = nx.community.modularity(projection, groups, resolution=resolution)
    else:
        groups = [{n} for n in projection]
        modularity = None
    groups = sorted((sorted(group) for group in groups), key=lambda g: g[0])
    communities = []
    for cid, members in enumerate(groups):
        universities = [nodes[n] for n in members if nodes[n]["type"] == "University"]
        regions = sorted(nodes[n]["name"] for n in members if nodes[n]["type"] == "Region")
        ranked = sorted(universities, key=lambda u: (
            u.get("typed", {}).get("UK_rank") is None,
            u.get("typed", {}).get("UK_rank") or 0, u["name"],
        ))
        examples = ", ".join(u["name"] for u in ranked[:3])
        summary = f"{len(universities)} universities"
        if regions:
            summary += ", regions: " + ", ".join(regions)
        if examples:
            summary += ", examples by UK rank: " + examples
        communities.append({"id": cid, "node_ids": members, "summary": summary + "."})
    return {"algorithm": "Louvain", "seed": seed, "resolution": resolution,
            "graph_fingerprint": graph_fingerprint(graph), "modularity": modularity,
            "communities": communities}


def retrieve_communities(question, graph, artifact, top_k=3):
    """Select communities containing names mentioned in the question."""
    if top_k < 1:
        raise ValueError("top_k must be positive")
    if artifact["graph_fingerprint"] != graph_fingerprint(graph):
        raise ValueError("Graph changed. Rebuild the community artifact.")
    mentioned = set()
    for key, node in graph["nodes"].items():
        if re.search(r"(?<!\w)" + re.escape(node["name"]) + r"(?!\w)",
                     question, re.IGNORECASE):
            mentioned.add(key)
    scored = []
    for community in artifact["communities"]:
        overlap = len(mentioned.intersection(community["node_ids"]))
        if overlap:
            scored.append((overlap, community))
    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    return {"communities": [c for _, c in scored[:top_k]],
            "matched_nodes": sorted(mentioned), "total_matches": len(scored),
            "truncated": len(scored) > top_k}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build")
    query = sub.add_parser("query")
    query.add_argument("question")
    query.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()
    graph = load_graph()
    if args.command == "build":
        artifact = detect_communities(graph)
        DEFAULT_COMMUNITIES.write_text(json.dumps(artifact, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved {len(artifact['communities'])} communities to {DEFAULT_COMMUNITIES}")
        print("Modularity:", artifact["modularity"])
    else:
        artifact = json.loads(DEFAULT_COMMUNITIES.read_text(encoding="utf-8"))
        result = retrieve_communities(args.question, graph, artifact, args.top_k)
        for community in result["communities"]:
            print(f"Community {community['id']}: {community['summary']}")
        if not result["communities"]:
            print("No named university or region matched.")


if __name__ == "__main__":
    main()
