"""
Theory / notation (used across Brandes implementations)

  d[v]     : Dist      (unweighted hop distance from source)
  σ[v]     : Sigma     (# shortest paths from source to v)
  δ[v]     : Delta     (single-source dependency accumulation for a fixed source s)
  BC[v]    : BC        (betweenness centrality accumulator)

Brandes paper:
  Ulrik Brandes (2001), "A Faster Algorithm for Betweenness Centrality"
"""

type VertexId = str
# d[v]: hop distance from source (unweighted)
type Dist = int
# σ[v]: number of shortest paths from source
type Sigma = float
# δ[v]: single-source dependency accumulation
type Delta = float
# BC[v]: betweenness centrality score
type BC = float

# Generic map for vertex -> value
type VertexMap[T] = dict[VertexId, T]

type Neighbors = set[VertexId]
type Adjacency = VertexMap[Neighbors]

type Predecessors = list[VertexId]
type VertexPredecessors = VertexMap[Predecessors]

# d[v], σ[v], δ[v]: maps indexed by vertex
type VertexDist = VertexMap[Dist]
type VertexSigma = VertexMap[Sigma]
type VertexDelta = VertexMap[Delta]

type VertexBetweenness = VertexMap[BC]
