"""Which micro-clusters to send: the exact value of a *set* of records.

With assignments fixed, node i's unsent residual in global cluster j is
r_j = sum_a u_{a,j}, where u_{a,j} is record a's contribution (current copy minus the
server's copy, centred at the server's centre c_j; a record that moved between clusters
contributes to two clusters). Sending a set S removes U_{S,j} = sum_{a in S} u_{a,j}, so the
reduction of the server's Lloyd excess (Proposition 1) is

    V(S) = sum_j ( ||r'_j||^2 - ||r'_j - U_{S,j}||^2 ) / N_j      (r' = r - deletions)
         = sum_{a in S} g_a  +  I(S),

    g_a  = sum_j ( 2 u_{a,j}.r'_j - ||u_{a,j}||^2 ) / N_j          (marginal value)
    I(S) = - sum_j (2 / N_j) sum_{a<b in S} u_{a,j}.u_{b,j}        (interaction)

Records have a fixed size on the wire, so a byte budget is a cardinality budget K.
Greedy top-K by g maximises the separable part exactly, and V(G) >= OPT_K - (I(S*) - I(G)).
This module makes those quantities computable so tests and experiment E15 can check them.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np

from .macro import sqdist


@dataclass
class Items:
    """Per-record contributions of a node's dirty micro-clusters (deletions are always sent)."""
    slots: list[int]
    clusters: list[np.ndarray]   # per record: cluster indices it touches (1 or 2)
    vecs: list[np.ndarray]       # per record: matching contribution vectors, shape (m, d)
    r: np.ndarray                # (k, d) node residual per cluster (records + deletions)
    base: np.ndarray             # (k, d) part of the residual removed by the deletions
    N: np.ndarray                # (k,) global cluster masses
    magnitude: np.ndarray        # per record: top-k magnitude score ||(dn, dLS, dSS)||


def items(node, now: float, centers: np.ndarray, weights: np.ndarray) -> Items:
    from .policies import _cf_pairs
    slots, dels = node.dirty()
    (n1, L1, S1), (n0, L0, S0), (nd, Ld, Sd) = _cf_pairs(node, now, slots, dels)
    k, d = centers.shape
    N = np.maximum(np.asarray(weights, float), 1e-9)

    def lab_of(n, L):
        return sqdist(L / np.maximum(n, 1e-12)[:, None], centers).argmin(1) if len(n) else np.zeros(0, int)
    has = n0 > 0
    a1 = lab_of(n1, L1)
    a0 = np.zeros(len(n0), int)
    if has.any():
        a0[has] = lab_of(n0[has], L0[has])
    U1 = L1 - n1[:, None] * centers[a1]
    U0 = np.where(has[:, None], L0 - n0[:, None] * centers[a0], 0.0)
    cl, vs = [], []
    for x in range(len(slots)):
        if not has[x] or a1[x] == a0[x]:
            cl.append(np.array([a1[x]]))
            vs.append((U1[x] - U0[x])[None])
        else:
            cl.append(np.array([a1[x], a0[x]]))
            vs.append(np.stack([U1[x], -U0[x]]))
    base = np.zeros((k, d))
    if len(nd):
        ad = lab_of(nd, Ld)
        np.add.at(base, ad, -(Ld - nd[:, None] * centers[ad]))
    r = base.copy()
    for c, v in zip(cl, vs):
        np.add.at(r, c, v)
    mag = np.sqrt((n1 - n0) ** 2 + np.linalg.norm(L1 - L0, axis=1) ** 2 + (S1 - S0) ** 2)
    return Items(list(slots), cl, vs, r, base, N, mag)


def from_vectors(clusters, vecs, base, N, magnitude=None) -> Items:
    """Build an instance directly (for tests and synthetic instances)."""
    base = np.asarray(base, float)
    r = base.copy()
    for c, v in zip(clusters, vecs):
        np.add.at(r, np.asarray(c), np.asarray(v, float))
    mag = np.zeros(len(vecs)) if magnitude is None else np.asarray(magnitude, float)
    return Items(list(range(len(vecs))), [np.asarray(c) for c in clusters],
                 [np.asarray(v, float) for v in vecs], r, base, np.asarray(N, float), mag)


def value(it: Items, S) -> float:
    """Exact excess reduction of sending records S plus all deletions.
    value(S) = value(()) + sum_{a in S} g_a + I(S)."""
    U = it.base.copy()
    for a in S:
        np.add.at(U, it.clusters[a], it.vecs[a])
    rem = it.r - U
    tot = (np.square(it.r).sum(1) - np.square(rem).sum(1)) / it.N
    return float(tot.sum())


def excess(it: Items) -> float:
    """The node's full share of the server's excess, sum_j ||r_j||^2 / N_j (Proposition 1)."""
    return float((np.square(it.r).sum(1) / it.N).sum())


def marginal(it: Items) -> np.ndarray:
    """g_a, taken after the (always sent) deletions: residual r - B."""
    rr = it.r - it.base
    g = np.zeros(len(it.vecs))
    for a, (c, v) in enumerate(zip(it.clusters, it.vecs)):
        g[a] = float(((2.0 * (v * rr[c]).sum(1) - (v * v).sum(1)) / it.N[c]).sum())
    return g


def interaction(it: Items, S) -> float:
    S = list(S)
    tot = 0.0
    for x in range(len(S)):
        for y in range(x + 1, len(S)):
            a, b = S[x], S[y]
            for ca, va in zip(it.clusters[a], it.vecs[a]):
                for cb, vb in zip(it.clusters[b], it.vecs[b]):
                    if ca == cb:
                        tot -= 2.0 * float(va @ vb) / it.N[ca]
    return tot


def top_k(score: np.ndarray, K: int) -> list[int]:
    return [int(a) for a in np.argsort(-score, kind="stable")[:K]]


def greedy_value(it: Items, K: int) -> list[int]:
    """FedCAST's rule: the K records of highest marginal value (only those with g > 0)."""
    g = marginal(it)
    return [a for a in top_k(g, K) if g[a] > 0]


def brute_force(it: Items, K: int) -> tuple[float, tuple]:
    best, arg = value(it, ()), ()
    n = len(it.vecs)
    for m in range(1, min(K, n) + 1):
        for S in combinations(range(n), m):
            v = value(it, S)
            if v > best + 1e-15:
                best, arg = v, S
    return best, arg


def seq_greedy(it: Items, K: int | None = None) -> tuple[list[int], np.ndarray, np.ndarray]:
    """Sequential greedy (FedCAST-v4's value ranking): repeatedly add the record with the
    largest marginal value given the records already chosen; stop at K or when no record
    has positive value. Returns (pick order, gain of each pick, final marginal of every record)."""
    rr = it.r - it.base
    left = set(range(len(it.vecs)))
    order, gains = [], []
    K = len(it.vecs) if K is None else K

    def g_of(a):
        c, v = it.clusters[a], it.vecs[a]
        return float(((2.0 * (v * rr[c]).sum(1) - (v * v).sum(1)) / it.N[c]).sum())
    while left and len(order) < K:
        best = max(left, key=g_of)
        gb = g_of(best)
        if gb <= 0:
            break
        order.append(best)
        gains.append(gb)
        left.discard(best)
        np.add.at(rr, it.clusters[best], -it.vecs[best])
    final = np.array([g_of(a) if a in left else 0.0 for a in range(len(it.vecs))])
    return order, np.array(gains), final
