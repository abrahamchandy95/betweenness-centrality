"""
Brandes Algorithm 1 — Forward Phase for unweighted graph

For a fixed source s, compute:
  d[·]     distances from s (hop count)
  σ[·]     number of shortest paths from s
  P[·]     predecessors on shortest paths from s
  S        stack/list of vertices in nondecreasing distance order

Pseudocode (Brandes Algorithm 1, forward part):

  input: graph G=(V,E), source s
  S <- empty stack
  for w in V:
    P[w] <- empty list
    σ[w] <- 0
    d[w] <- -1
  σ[s] <- 1
  d[s] <- 0
  Q <- queue with s
  while Q not empty:
    v <- pop(Q)
    push v onto S
    for w in Adj(v):
      if d[w] < 0:
        d[w] <- d[v] + 1
        push w onto Q
      if d[w] == d[v] + 1:
        σ[w] <- σ[w] + σ[v]
        append v to P[w]

  Ulrik Brandes (2001), "A Faster Algorithm for Betweenness Centrality"
"""

from collections import deque
from domain.graph import UnweightedGraph
from domain.types import VertexId, Dist
from .state import ShortestPathState


def forward_bfs(
    graph: UnweightedGraph,
    source: VertexId,
    *,
    vertices: list[VertexId],
) -> ShortestPathState:
    """
    Forward pass (unweighted SSSP from a single source).

    Produces the per-source artifacts needed by the backward accumulation step:
      - stack S in nondecreasing distance order
      - predecessor lists P[w]
      - shortest-path counts σ[w]
      - distances d[w]
    """
    state = ShortestPathState.initialize(source=source, vertices=vertices)

    state.dist[source] = 0
    state.sigma[source] = 1.0

    q: deque[VertexId] = deque([source])

    while q:
        v = q.popleft()
        state.stack.append(v)

        dv: Dist = state.dist[v]

        # Deterministic neighbor iteration
        for w in sorted(graph.neighbors(v)):
            if state.dist[w] < 0:
                state.dist[w] = dv + 1
                q.append(w)

            if state.dist[w] == dv + 1:
                state.sigma[w] += state.sigma[v]
                state.pred[w].append(v)

    return state
