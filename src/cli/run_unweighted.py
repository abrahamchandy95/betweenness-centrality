import argparse
from pathlib import Path

from algorithms.brandes.unweighted import calculate_score
from graph_io.load_unweighted_graph import load_unweighted_edge_csv


class Args(argparse.Namespace):
    path: Path
    directed: bool
    normalized: bool
    endpoints: bool

    def __init__(self) -> None:
        super().__init__()
        self.path = Path(".")
        self.directed = False
        self.normalized = False
        self.endpoints = False


def parse_args() -> Args:
    parser = argparse.ArgumentParser(
        description="Run Brandes betweenness (unweighted) on a 2-column CSV edge list."
    )

    _ = parser.add_argument("path", type=Path, help="Path to CSV with columns: src,dst")
    _ = parser.add_argument(
        "--directed", action="store_true", help="Treat edges as directed"
    )
    _ = parser.add_argument(
        "--normalized", action="store_true", help="Normalize scores (NetworkX-style)"
    )
    _ = parser.add_argument(
        "--endpoints", action="store_true", help="Include endpoints (NetworkX-style)"
    )

    args = parser.parse_args(namespace=Args())

    return args


def main() -> None:
    args = parse_args()

    g = load_unweighted_edge_csv(args.path, directed=args.directed)
    bc = calculate_score(g, normalized=args.normalized, endpoints=args.endpoints)

    for v, score in sorted(bc.items(), key=lambda kv: kv[1], reverse=True):
        print(f"{v}\t{score}")


if __name__ == "__main__":
    main()
