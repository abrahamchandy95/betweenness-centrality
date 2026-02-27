"""
Graph interface used by Brandes unweighted algorithm

Brandes Algorithm 1 assumes access to adjacency:

  for each source s in V:
    BFS explores neighbors(w) for w in adjacency[v]

The algorithm needs:
  - directed flag (affects later correction / conventions)
  - vertices() iterator
  - neighbors(v) adjacency lookup

Brandes paper:
  Ulrik Brandes (2001), "A Faster Algorithm for Betweenness Centrality"
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from domain.types import Adjacency, Neighbors, VertexId


class UnweightedGraph(Protocol):
    """Interface for an unweighted graph"""

    @property
    def directed(self) -> bool: ...

    def vertices(self) -> Iterable[VertexId]: ...

    def neighbors(self, v: VertexId) -> Neighbors: ...


@dataclass(slots=True, kw_only=True)
class AdjacencyUnweighted:
    adjacency: Adjacency
    directed: bool = False

    def vertices(self) -> Iterable[VertexId]:
        return self.adjacency.keys()

    def neighbors(self, v: VertexId) -> Neighbors:
        return self.adjacency[v]
