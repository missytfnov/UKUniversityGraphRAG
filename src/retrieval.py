"""Build and query a small, serializable knowledge graph for UK universities.

The module uses only the Python standard library. CSV values are retained as
source strings and supplemented with typed values for ranking, percentages,
numeric attributes, and student/staff count ranges.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any, Iterable

DEFAULT_CSV = Path(__file__).resolve().parents[1] / "data" / "uk_universities.csv"
DEFAULT_GRAPH = Path(__file__).resolve().parents[1] / "data" / "universities_graph.json"
NAME_COLUMN = "University_name"
REGION_COLUMN = "Region"
PERCENT_COLUMNS = {"International_students", "Student_satisfaction"}
RANGE_COLUMNS = {"Student_enrollment", "Academic_staff"}
NUMERIC_COLUMNS = {
    "Founded_year", "UK_rank", "World_rank", "CWUR_score",
    "Minimum_IELTS_score", "UG_average_fees_(in_pounds)",
    "PG_average_fees_(in_pounds)",
    "Estimated_cost_of_living_per_year_(in_pounds)", "Latitude", "Longitude",
}


def _clean_cell(value: str | None) -> str | None:
    value = (value or "").strip()
    return value or None


def _number(value: str | None) -> int | float | None:
    if not value:
        return None
    try:
        result = float(value.replace(",", "").replace("£", "").strip())
        return int(result) if result.is_integer() else result
    except ValueError:
        return None


def _range(value: str | None) -> dict[str, int | None] | None:
    """Parse e.g. '20,000-24,999' or 'over-5,000' without losing source text."""
    if not value:
        return None
    nums = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", value)]
    if not nums:
        return None
    lower = nums[0]
    if value.casefold().startswith(("over", "more than", ">")):
        return {"min": lower, "max": None}
    if value.casefold().startswith(("under", "less than", "<")):
        return {"min": None, "max": lower}
    return {"min": lower, "max": nums[1] if len(nums) > 1 else lower}


def load_dataset(csv_path: str | Path = DEFAULT_CSV) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Read and normalize the CSV; return rows plus a compact cleaning report."""
    path = Path(csv_path)
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = [h.strip() for h in (reader.fieldnames or [])]
        if NAME_COLUMN not in headers:
            raise ValueError(f"Required column {NAME_COLUMN!r} is missing")
        rows, seen, duplicates = [], set(), []
        missing_by_column = {h: 0 for h in headers}
        for line_no, raw in enumerate(reader, start=2):
            row = {h: _clean_cell(raw.get(h) or raw.get(next((x for x in raw if x.strip() == h), h))) for h in headers}
            name = row.get(NAME_COLUMN)
            if not name:
                duplicates.append({"line": line_no, "reason": "missing university name"})
                continue
            key = name.casefold()
            if key in seen:
                duplicates.append({"line": line_no, "reason": "duplicate university", "name": name})
                continue
            seen.add(key)
            for h, value in row.items():
                if value is None:
                    missing_by_column[h] += 1
            row["_typed"] = {}
            for col in headers:
                value = row[col]
                if col in PERCENT_COLUMNS:
                    row["_typed"][col] = _number(value.rstrip("%")) if value else None
                elif col in RANGE_COLUMNS:
                    row["_typed"][col] = _range(value)
                elif col in NUMERIC_COLUMNS:
                    row["_typed"][col] = _number(value)
                else:
                    row["_typed"][col] = value
            rows.append(row)
    report = {
        "source": str(path), "row_count": len(rows), "columns": headers,
        "missing_by_column": missing_by_column, "skipped_rows": duplicates,
        "representations": {
            "all_columns": "Original column names and cleaned source values are preserved as strings (empty cells become null).",
            "rankings": "UK_rank and World_rank have numeric typed values; source text is retained.",
            "percentages": "International_students and Student_satisfaction are numeric percentage points (e.g. '85.50%' -> 85.5); source text is retained.",
            "student_count_ranges": "Student_enrollment and Academic_staff retain their source range text and gain inclusive min/max bounds; open-ended 'over' ranges have max=null.",
            "other_numeric": "Year, score, fee, cost, IELTS, and coordinates have numeric typed values where parsing succeeds; source text is retained.",
        },
    }
    return rows, report


def build_graph(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Build a property graph represented as JSON-friendly nodes and edges."""
    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, str]] = []
    for row in rows:
        name = row[NAME_COLUMN]
        nodes[f"university:{name}"] = {"type": "University", "name": name, "properties": {k: v for k, v in row.items() if k != "_typed"}, "typed": row["_typed"]}
        region = row.get(REGION_COLUMN)
        if region:
            nodes.setdefault(f"region:{region}", {"type": "Region", "name": region})
            edges.append({"source": f"university:{name}", "relation": "located_in", "target": f"region:{region}"})
    return {"format": "uk-university-property-graph-v1", "nodes": nodes, "edges": edges}


def save_graph(graph: dict[str, Any], path: str | Path = DEFAULT_GRAPH) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_graph(path: str | Path = DEFAULT_GRAPH) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


class UniversityRetriever:
    """Structured retriever over the serialized university property graph."""
    def __init__(self, graph: dict[str, Any]):
        self.graph = graph
        self.universities = [n for n in graph["nodes"].values() if n["type"] == "University"]
        self._by_name = {n["name"].casefold(): n for n in self.universities}

    @classmethod
    def from_file(cls, path: str | Path = DEFAULT_GRAPH) -> "UniversityRetriever":
        return cls(load_graph(path))

    def _university(self, name: str) -> dict[str, Any]:
        exact = self._by_name.get(name.casefold().strip())
        if exact:
            return exact
        matches = [u for key, u in self._by_name.items() if name.casefold().strip() in key]
        if len(matches) == 1:
            return matches[0]
        raise KeyError(f"University not found or ambiguous: {name}")

    @staticmethod
    def _record(node: dict[str, Any]) -> dict[str, Any]:
        return {"name": node["name"], "properties": node["properties"], "typed": node["typed"]}

    def university_facts(self, name: str, fields: Iterable[str] | None = None) -> dict[str, Any]:
        node = self._university(name)
        record = self._record(node)
        if fields is not None:
            requested = list(fields)
            record["properties"] = {k: node["properties"].get(k) for k in requested}
            record["typed"] = {k: node["typed"].get(k) for k in requested}
        return {"type": "university_facts", "count": 1, "results": [record]}

    def universities_in_region(self, region: str) -> dict[str, Any]:
        target = region.casefold().strip()
        results = [self._record(u) for u in self.universities if (u["properties"].get(REGION_COLUMN) or "").casefold() == target]
        return {"type": "region_lookup", "region": region, "count": len(results), "results": results}

    def rankings(self, ranking: str = "UK_rank", limit: int | None = None, ascending: bool = True) -> dict[str, Any]:
        if ranking not in {"UK_rank", "World_rank", "CWUR_score"}:
            raise ValueError("ranking must be UK_rank, World_rank, or CWUR_score")
        ordered = sorted(self.universities, key=lambda u: (u["typed"].get(ranking) is None, u["typed"].get(ranking) if ascending else -(u["typed"].get(ranking) or 0)))
        if limit is not None:
            ordered = ordered[:max(0, limit)]
        results = [{"name": u["name"], "value": u["typed"].get(ranking), "source_value": u["properties"].get(ranking)} for u in ordered]
        return {"type": "ranking", "field": ranking, "count": len(results), "results": results}

    def compare_universities(self, first: str, second: str, fields: Iterable[str] | None = None) -> dict[str, Any]:
        a, b = self._university(first), self._university(second)
        selected = list(fields) if fields is not None else list(a["properties"])
        return {"type": "university_comparison", "count": 2, "universities": [a["name"], b["name"]], "fields": {f: {a["name"]: a["properties"].get(f), b["name"]: b["properties"].get(f)} for f in selected}}

    def answer(self, question: str) -> dict[str, Any]:
        """A small intent router for common English/Indonesian demo questions."""
        q = question.casefold()
        named = [u["name"] for u in sorted(self.universities, key=lambda x: len(x["name"]), reverse=True) if u["name"].casefold() in q]
        if len(named) >= 2:
            return self.compare_universities(named[0], named[1])
        if named:
            return self.university_facts(named[0])
        if any(word in q for word in ("rank", "peringkat", "tertinggi", "terbaik", "highest", "top")):
            field = "World_rank" if "world" in q or "dunia" in q else "UK_rank"
            return self.rankings(field, limit=10)
        for node in self.graph["nodes"].values():
            if node["type"] == "Region" and node["name"].casefold() in q:
                return self.universities_in_region(node["name"])
        return {"type": "not_found", "count": 0, "results": [], "message": "No university or region matched. Use a university name, region, or ranking request."}
