"""
Brandes Algorithm 1 (per-source state)

Inside the loop over sources s, Brandes maintains:

  S        : stack of vertices in order of nondecreasing distance from s
  P[w]     : list of predecessors of w on shortest paths from s
  σ[w]     : number of shortest paths from s to w
  d[w]     : distance from s to w
"""

from dataclasses import dataclass

from domain.types import (
    VertexId,
    VertexDist,
    VertexSigma,
    VertexPredecessors,
)


@dataclass(slots=True, kw_only=True)
class ShortestPathState:
    """Data for one source s (fully initialized)."""

    source: VertexId
    stack: list[VertexId]
    pred: VertexPredecessors
    sigma: VertexSigma
    dist: VertexDist

    @classmethod
    def initialize(
        cls, *, source: VertexId, vertices: list[VertexId]
    ) -> "ShortestPathState":
        dist: VertexDist = {v: -1 for v in vertices}
        sigma: VertexSigma = {v: 0.0 for v in vertices}
        pred: VertexPredecessors = {v: [] for v in vertices}
        stack: list[VertexId] = []
        return cls(source=source, stack=stack, pred=pred, sigma=sigma, dist=dist)
