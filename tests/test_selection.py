"""Checks of the selection results (Proposition 3 and 4 in the paper)."""
import numpy as np

from fedcast import codec, selection as sel
from fedcast.coordinator import Coordinator
from fedcast.microcluster import MCParams
from fedcast.node import EdgeNode
from fedcast.policies import Naive, _per_mc_lloyd


def _random_instance(r, n=7, k=3, d=4, distinct=False):
    clusters = [[a % k] if distinct else [int(r.integers(k))] for a in range(n)]
    if not distinct:   # some records moved between two clusters
        for a in range(0, n, 3):
            b = int(r.integers(k))
            if b != clusters[a][0]:
                clusters[a] = [clusters[a][0], b]
    vecs = [r.normal(size=(len(c), d)) for c in clusters]
    base = r.normal(scale=0.3, size=(k, d))
    N = r.uniform(5, 50, k)
    return sel.from_vectors(clusters, vecs, base, N, magnitude=r.uniform(0, 1, n))


def test_value_decomposes_into_marginals_plus_interaction():
    r = np.random.default_rng(0)
    for _ in range(50):
        it = _random_instance(r)
        g = sel.marginal(it)
        for S in [(0,), (1, 4), (0, 2, 5, 6), tuple(range(7))]:
            lhs = sel.value(it, S) - sel.value(it, ())
            assert np.isclose(lhs, g[list(S)].sum() + sel.interaction(it, S))


def test_sending_everything_removes_the_whole_excess():
    r = np.random.default_rng(1)
    for _ in range(20):
        it = _random_instance(r)
        assert np.isclose(sel.value(it, range(7)), sel.excess(it))


def test_greedy_is_optimal_without_interaction():
    """Records in distinct global clusters do not interact: top-K by value is exactly optimal."""
    r = np.random.default_rng(2)
    for _ in range(30):
        it = _random_instance(r, n=6, k=6, distinct=True)
        for K in (1, 2, 3):
            G = sel.greedy_value(it, K)
            assert np.isclose(sel.value(it, G), sel.brute_force(it, K)[0])


def test_greedy_gap_is_bounded_by_interaction():
    """value(G) >= OPT_K - (I(S*) - I(G)) for every instance and budget."""
    r = np.random.default_rng(3)
    for _ in range(40):
        it = _random_instance(r)
        for K in (1, 2, 4):
            G = sel.greedy_value(it, K)
            opt, S = sel.brute_force(it, K)
            gap = sel.interaction(it, S) - sel.interaction(it, G)
            assert sel.value(it, G) >= opt - gap - 1e-9


def test_magnitude_ranking_can_be_arbitrarily_worse():
    """A cluster growing in place has a large change but zero value; a little new mass far
    from the centre is valuable. Top-1 by magnitude removes nothing, top-1 by value removes
    an excess that grows without bound with the distance D."""
    c = np.array([3.0, -2.0])
    for D in (1.0, 10.0, 100.0):
        m, eps = 100.0 * D ** 2, 2.0      # enough in-place growth to dominate the magnitude
        far = c + np.array([D, 0.0])
        # record A: m points added exactly at the centre; record B: eps points at distance D
        uA, uB = m * c - m * c, eps * far - eps * c
        magA = np.sqrt(m ** 2 + np.linalg.norm(m * c) ** 2 + (m * c @ c) ** 2)
        magB = np.sqrt(eps ** 2 + np.linalg.norm(eps * far) ** 2 + (eps * far @ far) ** 2)
        assert magA > magB
        it = sel.from_vectors([[0], [0]], [uA[None], uB[None]], np.zeros((1, 2)), [1000.0],
                              magnitude=[magA, magB])
        by_mag = sel.top_k(it.magnitude, 1)
        by_val = sel.greedy_value(it, 1)
        assert sel.value(it, by_mag) == 0.0
        assert np.isclose(sel.value(it, by_val), (eps * D) ** 2 / 1000.0)


def test_items_match_the_policy_and_proposition_1():
    """selection.items on a real node agrees with FedCAST's ranking code and with Prop. 1."""
    d = 3
    node = EdgeNode(0, d, MCParams(max_mc=12, half_life=1e9), Naive())
    r = np.random.default_rng(4)
    X = r.normal(size=(300, d)) * 2
    for i, x in enumerate(X[:200]):
        node.ingest(x, i * 0.1)
    s = node.build(20.0)
    node.commit(s, len(codec.encode_summary(s)))
    coord = Coordinator(k=3, dim=d, half_life=1e9)
    coord.apply(s)
    g = coord.aggregate(20.0)
    for i, x in enumerate(X[200:] + np.array([4.0, 0, 0])):   # drift after the sync
        node.ingest(x, 20.0 + i * 0.1)
    now = 30.0
    it = sel.items(node, now, g.centers, g.weights)
    slots, dels = node.dirty()
    _, e_s, _, _, _ = _per_mc_lloyd(node, now, slots, dels, g.centers, g.weights)
    if not dels:      # the policy's marginal equals the exact one when there are no deletions
        assert np.allclose(np.maximum(sel.marginal(it), 0), e_s)
    assert np.isclose(sel.value(it, range(len(it.vecs))), sel.excess(it))


def test_v4_sequential_gains_are_exact_and_never_negative():
    """FedCAST-v4's scores: the gains of its picks add up to the exact value of the picked set,
    and no record with negative value is ever picked."""
    from fedcast.policies import _per_mc_seq
    d = 3
    r = np.random.default_rng(5)
    for trial in range(5):
        node = EdgeNode(0, d, MCParams(max_mc=12, half_life=1e9), Naive())
        X = r.normal(size=(300, d)) * 2
        for i, x in enumerate(X[:200]):
            node.ingest(x, i * 0.1)
        s = node.build(20.0)
        node.commit(s, 0)
        coord = Coordinator(k=3, dim=d, half_life=1e9)
        coord.apply(s)
        g = coord.aggregate(20.0)
        for i, x in enumerate(X[200:] + r.normal(0, 3, d)):
            node.ingest(x, 20.0 + i * 0.1)
        slots, dels = node.dirty()
        _, gains, _, _, _, harmful, picks = _per_mc_seq(node, 30.0, slots, dels, g.centers, g.weights)
        it = sel.items(node, 30.0, g.centers, g.weights)
        picked = [a for a in range(len(slots)) if gains[a] > 0]
        assert np.isclose(gains.sum(), sel.value(it, picked) - sel.value(it, ()))
        assert (gains >= 0).all() and not (harmful & (gains > 0)).any()
        # the policy's vectorised greedy and the reference implementation pick the same records
        ref, ref_gains, _ = sel.seq_greedy(it)
        assert list(picks) == ref and np.allclose(gains[picks], ref_gains)
