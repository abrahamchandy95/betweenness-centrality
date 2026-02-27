from dataclasses import dataclass
from math import isclose
from pathlib import Path
from typing import cast

import networkx as nx
from networkx.algorithms.centrality.betweenness import betweenness_centrality

from algorithms.brandes.unweighted import calculate_score
from domain.graph import UnweightedGraph
from domain.types import VertexId
from graph_io.load_unweighted_graph import load_unweighted_edge_csv


type NxGraph = nx.Graph[VertexId] | nx.DiGraph[VertexId]


@dataclass(frozen=True, slots=True)
class Case:
    name: str
    csv: str
    directed: bool


SUITE: tuple[Case, ...] = (
    Case("Empty", "empty_graph_edges.csv", False),
    Case("Hub_Spoke", "hubspoke_edges.csv", False),
    Case("Hub_Spoke_Directed", "hubspoke_edges.csv", True),
    Case("Line", "line_edges.csv", False),
    Case("Line_Directed", "line_edges.csv", True),
    Case("Ring", "ring_edges.csv", False),
    Case("Ring_Directed", "ring_edges.csv", True),
    Case("Tree", "tree_edges.csv", False),
    Case("Tree_Directed", "tree_edges.csv", True),
)


def to_nx(graph: UnweightedGraph) -> NxGraph:
    nx_graph: NxGraph

    if graph.directed:
        nx_graph = cast(NxGraph, nx.DiGraph())
    else:
        nx_graph = cast(NxGraph, nx.Graph())

    for u in graph.vertices():
        for v in graph.neighbors(u):
            _ = nx_graph.add_edge(u, v)

    return nx_graph


def assert_dict_allclose(
    actual: dict[VertexId, float],
    expected: dict[VertexId, float],
    *,
    rel: float = 1e-12,
    abs: float = 1e-12,
) -> None:
    assert actual.keys() == expected.keys()
    for k in actual:
        assert isclose(actual[k], expected[k], rel_tol=rel, abs_tol=abs), (
            f"{k}: ours={actual[k]} nx={expected[k]}"
        )


def test_suite_matches_networkx() -> None:
    data_dir = Path("data/raw/unweighted_edges")

    for case in SUITE:
        path = data_dir / case.csv
        g = load_unweighted_edge_csv(path, directed=case.directed)

        ours = calculate_score(g, normalized=False, endpoints=False)

        nx_g = to_nx(g)
        theirs: dict[VertexId, float] = betweenness_centrality(
            nx_g,
            normalized=False,
            endpoints=False,
            weight=None,
        )

        assert all(v >= -1e-15 for v in ours.values()), (
            f"{case.name}: negative score detected"
        )

        assert_dict_allclose(ours, theirs)
