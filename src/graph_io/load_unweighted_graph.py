import csv
from pathlib import Path

from domain.graph import AdjacencyUnweighted
from domain.types import VertexId, Adjacency


def load_unweighted_edge_csv(path: Path, *, directed: bool) -> AdjacencyUnweighted:
    """
    Load an unweighted edge list CSV with two columns: src,dst.

    Handles:
      - "(empty)" files
      - duplicate edges
      - self-loops (kept; they don't affect BFS shortest paths)
    """
    adjacency: Adjacency = {}

    def ensure(v: VertexId) -> None:
        if v not in adjacency:
            adjacency[v] = set()

    with path.open(newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            if len(row) == 1 and row[0].strip() == "(empty)":
                continue
            u = row[0].strip()
            v = row[1].strip()
            ensure(u)
            ensure(v)

            adjacency[u].add(v)
            if not directed:
                adjacency[v].add(u)

    return AdjacencyUnweighted(adjacency=adjacency, directed=directed)
