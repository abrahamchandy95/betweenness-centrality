"""
Brandes Algorithm 1 — Backward Phase (dependency accumulation)

  We are inside the outer loop "for each source s in V".
  In the paper, the dependency is written as δ_{s•}(v). In Algorithm 1,
  the subscript (s•) is omitted because s is fixed inside that loop, so the
  pseudocode uses δ[v] as shorthand for δ_{s•}(v).

  Compute δ_{s•}(v) for all v, by traversing vertices in reverse distance order,
  then add δ_{s•}(w) into BC[w] for all w ≠ s.

Pseudocode (Algorithm 1, backward part), adapted:
  delta[v] <- 0 for all v
  while stack S not empty:
    w <- pop(S)
    for v in P[w]:
      delta[v] <- delta[v] + (sigma[v]/sigma[w]) * (1 + delta[w])
    if w != s:
      BC[w] <- BC[w] + delta[w]

Reference:
  Ulrik Brandes (2001), "A Faster Algorithm for Betweenness Centrality"
"""

from domain.types import VertexDelta, VertexBetweenness
from .state import ShortestPathState


def dependencies(state: ShortestPathState) -> VertexDelta:
    """
    Compute δ for a fixed source s (δ[v] ≡ δ_{s•}(v)).

    Returns:
      A mapping v -> δ[v]. Unreachable vertices remain 0.0.

    Contract with forward pass:
      - state.stack lists reachable vertices in nondecreasing distance order,
        so iterating reversed(state.stack) yields nonincreasing distance order.
      - For all w in state.stack, sigma[w] > 0.
    """
    delta: VertexDelta = {v: 0.0 for v in state.dist.keys()}

    for w in reversed(state.stack):
        sigma_w = state.sigma[w]
        if sigma_w == 0.0:
            raise ValueError(f"sigma[{w}] is 0. Forward pass invariant violated.")

        coeff = (1.0 + delta[w]) / sigma_w
        for v in state.pred[w]:
            # Equivalent to: delta[v] += (sigma[v] / sigma[w]) * (1 + delta[w])
            delta[v] += state.sigma[v] * coeff

    return delta


def accumulate(state: ShortestPathState, bc: VertexBetweenness) -> None:
    """
    Accumulate betweenness contribution for a single source s (endpoints excluded).

    Updates:
      For all w != s that are reachable from s:
        BC[w] += δ[w]
    """
    s = state.source
    delta: VertexDelta = {v: 0.0 for v in state.dist.keys()}

    for w in reversed(state.stack):
        sigma_w = state.sigma[w]
        if sigma_w == 0.0:
            raise ValueError(f"sigma[{w}] is 0. Forward pass invariant violated.")

        coeff = (1.0 + delta[w]) / sigma_w
        for v in state.pred[w]:
            delta[v] += state.sigma[v] * coeff

        if w != s:
            bc[w] += delta[w]


def accumulate_endpoints(state: ShortestPathState, bc: VertexBetweenness) -> None:
    """
    Accumulate betweenness contribution for a single source s (endpoints included).

    Updates (NetworkX-style shape):
      - BC[s] += |S| - 1              (source endpoint counted once per reachable target)
      - For each reachable w != s:
          BC[w] += δ[w] + 1           (dependency plus target endpoint)

    This keeps the endpoint behavior inside accumulation (less drift risk).
    """
    s = state.source
    bc[s] += float(len(state.stack) - 1)

    delta: VertexDelta = {v: 0.0 for v in state.dist.keys()}

    for w in reversed(state.stack):
        sigma_w = state.sigma[w]
        if sigma_w == 0.0:
            raise ValueError(f"sigma[{w}] is 0. Forward pass invariant violated.")

        coeff = (1.0 + delta[w]) / sigma_w
        for v in state.pred[w]:
            delta[v] += state.sigma[v] * coeff

        if w != s:
            bc[w] += delta[w] + 1.0
