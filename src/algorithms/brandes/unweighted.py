"""
Brandes (2001) — Betweenness Centrality in Unweighted Graphs
===========================================================

Let G=(V,E). For vertices s,t,v in V:

- σ_st     : number of shortest paths from s to t
- σ_st(v)  : number of shortest paths from s to t that pass through v

Pair-dependency:
    δ_st(v) = σ_st(v) / σ_st

Betweenness centrality:
    C_B(v) = Σ_{s != v != t} δ_st(v)

Brandes' key idea is to avoid summing all pair-dependencies explicitly by using
"single-source dependency":

    δ_{s•}(v) = Σ_{t in V} δ_st(v)

so that:
    C_B(v) = Σ_{s in V} δ_{s•}(v)

Theorem 6 (Brandes 2001) gives the recursion used in the backward phase.
Let P_s(w) be the set of predecessors of w on shortest paths from s:

    δ_{s•}(v) = Σ_{w : v in P_s(w)} (σ_sv / σ_sw) * (1 + δ_{s•}(w))

Algorithm 1 (unweighted) implements this in two phases for each source s:
  1) Forward BFS: compute d[·], σ[·], P[·], and a stack S in nondecreasing distance order.
  2) Backward accumulation: traverse S in reverse (nonincreasing distance order) to compute δ[·]
     and then add δ[w] into C_B(w) for w != s.

For undirected graphs, shortest paths are counted twice (s→t and t→s),
so final C_B values should be divided by 2.

References:
  Ulrik Brandes (2001), "A Faster Algorithm for Betweenness Centrality"
  https://snap.stanford.edu/class/cs224w-readings/brandes01centrality.pdf
"""

from domain.graph import UnweightedGraph
from domain.types import VertexBetweenness

from .backward_accumulate import accumulate, accumulate_endpoints
from .forward_bfs import forward_bfs
from .postprocess import normalize, undirected_correction


def calculate_score(
    graph: UnweightedGraph,
    *,
    normalized: bool = False,
    endpoints: bool = False,
) -> VertexBetweenness:
    """
    Compute betweenness centrality scores using Brandes' unweighted algorithm.

    Implementation pattern:
      1) Core loop computes ordered-pair contributions (natural for Brandes).
      2) Postprocess:
         - undirected correction (½) if needed (Brandes) :contentReference[oaicite:6]{index=6}
         - normalization using N(N-1) vs N(N-1)/2 (NetworkX convention) :contentReference[oaicite:7]{index=7}
    """
    vertices = list(graph.vertices())
    bc: VertexBetweenness = {v: 0.0 for v in vertices}

    for s in vertices:
        state = forward_bfs(graph, s, vertices=vertices)

        if endpoints:
            accumulate_endpoints(state, bc)
        else:
            accumulate(state, bc)

    if not graph.directed:
        undirected_correction(bc)

    if normalized:
        normalize(bc, n=len(vertices), directed=graph.directed, endpoints=endpoints)

    return bc
