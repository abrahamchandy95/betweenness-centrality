from domain.types import VertexBetweenness


def undirected_correction(bc: VertexBetweenness) -> None:
    """
    Convert ordered-pair accumulation into undirected-pair results.

    Brandes notes: for undirected graphs, shortest paths are counted twice
    (s→t and t→s), so divide final scores by 2. :contentReference[oaicite:4]{index=4}
    """
    for v in bc:
        bc[v] *= 0.5


def normalize(
    bc: VertexBetweenness,
    *,
    n: int,
    directed: bool,
    endpoints: bool,
) -> None:
    """
    Normalize scores in-place using the standard N(N-1) vs N(N-1)/2 convention.

    NetworkX documents:
      - directed: divide by N(N-1)
      - undirected: divide by N(N-1)/2
    where N = n if endpoints else n-1. :contentReference[oaicite:5]{index=5}
    """
    if n <= 2:
        return

    N = n if endpoints else (n - 1)
    if N <= 1:
        return

    denom = N * (N - 1)
    scale = (1.0 / denom) if directed else (2.0 / denom)

    for v in bc:
        bc[v] *= scale
