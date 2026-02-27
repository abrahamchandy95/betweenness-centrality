import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict

from algorithms.brandes.unweighted import calculate_score
from domain.types import VertexId
from graph_io.load_unweighted_graph import load_unweighted_edge_csv


@dataclass(frozen=True, slots=True)
class Job:
    input_csv: str
    directed: bool
    output_json: str


# Standard export set (unweighted CSVs with 2 columns: src,dst)
SUITE: tuple[Job, ...] = (
    Job("empty_graph_edges.csv", False, "Empty.json"),
    Job("hubspoke_edges.csv", False, "Hub_Spoke.json"),
    Job("hubspoke_edges.csv", True, "Hub_Spoke_Directed.json"),
    Job("line_edges.csv", False, "Line.json"),
    Job("line_edges.csv", True, "Line_Directed.json"),
    Job("ring_edges.csv", False, "Ring.json"),
    Job("ring_edges.csv", True, "Ring_Directed.json"),
    Job("tree_edges.csv", False, "Tree.json"),
    Job("tree_edges.csv", True, "Tree_Directed.json"),
)


class ScoreEntry(TypedDict):
    Vertex_ID: VertexId
    score: int | float


class OutputItem(TypedDict):
    top_scores: list[ScoreEntry]


class Args(argparse.Namespace):
    data_dir: Path
    out_dir: Path
    normalized: bool
    endpoints: bool
    top: int

    def __init__(self) -> None:
        super().__init__()
        self.data_dir = Path("data/raw/unweighted_edges")
        self.out_dir = Path("data/out/unweighted_json")
        self.normalized = False
        self.endpoints = False
        self.top = 0  # 0 => write all vertices


def parse_args() -> Args:
    parser = argparse.ArgumentParser(
        description="Export Brandes betweenness (unweighted) outputs to JSON for a standard suite."
    )

    _ = parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/raw/unweighted_edges"),
        help="Directory containing unweighted edge CSVs (2 columns: src,dst)",
    )
    _ = parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data/out/unweighted_json"),
        help="Output directory for JSON files",
    )
    _ = parser.add_argument(
        "--normalized",
        action="store_true",
        help="Normalize scores (NetworkX-style)",
    )
    _ = parser.add_argument(
        "--endpoints",
        action="store_true",
        help="Include endpoints (NetworkX-style)",
    )
    _ = parser.add_argument(
        "--top",
        type=int,
        default=0,
        help="Write only top-K vertices by score (0 means write all)",
    )

    args = parser.parse_args(namespace=Args())
    if args.top < 0:
        raise ValueError("--top must be >= 0")
    return args


def _json_number(x: float) -> int | float:
    """Emit ints when the float is extremely close to an int (nicer JSON)."""
    xi = int(round(x))
    return xi if abs(x - xi) < 1e-12 else x


def _format_output(scores: dict[VertexId, float], *, top: int) -> list[OutputItem]:
    # Deterministic ordering: score desc, then vertex id asc.
    items = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    if top > 0:
        items = items[:top]

    top_scores: list[ScoreEntry] = [
        {"Vertex_ID": v, "score": _json_number(score)} for v, score in items
    ]
    return [{"top_scores": top_scores}]


def main() -> None:
    args = parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for job in SUITE:
        input_path = args.data_dir / job.input_csv
        output_path = args.out_dir / job.output_json

        graph = load_unweighted_edge_csv(input_path, directed=job.directed)
        bc = calculate_score(
            graph, normalized=args.normalized, endpoints=args.endpoints
        )

        payload = _format_output(bc, top=args.top)

        with output_path.open("w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
            _ = f.write("\n")

        print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
