"""E15: how close is FedCAST's selection to the optimal one, on real node states?

During FedCAST-v3 runs, every 30 s each node's pending records form one instance of the
selection problem: choose K records (a byte budget; records have a fixed size) to maximise
the exact excess reduction V(S). We solve it by brute force (up to 14 candidates; larger
instances use a random 14-record subset of candidates, the rest stay unsent) and compare

  greedy-value   top-K by exact marginal value (Proposition 3)
  fedcast-v3     the v3 ranking (value + magnitude tie-break)
  fedcast-v4     sequential greedy on the exact set value, no harmful records, safe tie-break
  top-k          top-K by change magnitude (the strongest baseline's rule)

  python experiments/e15_selection.py            # -> results/E15.json, results/tables/e15_selection.md
"""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fedcast import selection as sel  # noqa: E402
from fedcast.data import load  # noqa: E402
from fedcast.sim import SimConfig, run  # noqa: E402

BASE = dict(duration=300.0, nodes=10, links=["wan", "cellular"], method="fedcast",
            rank="lloyd+", quant=True, overflow=True)
SETTINGS = {
    "SynDrift": ("syndrift", "dirichlet:0.3"),
    "Pen-Digits (evolving)": ("pendigits", "evolve:0.3"),
    "NSL-KDD (evolving)": ("nslkdd", "evolve:0.3"),
    "Gas (natural)": ("gas", "dirichlet:0.3"),
    "CoverType (natural)": ("covtype", "dirichlet:0.3"),
    "Intel Lab (natural)": ("intel", "natural"),
}
KS = (1, 2, 4)
MAXC = 14


def restrict(it: sel.Items, cand: list[int]) -> sel.Items:
    return sel.Items([it.slots[a] for a in cand], [it.clusters[a] for a in cand],
                     [it.vecs[a] for a in cand], it.r, it.base, it.N, it.magnitude[cand])


def job(args):
    name, B, seed = args
    dsn, part = SETTINGS[name]
    ds = load(dsn, max_points=60000)
    rng = np.random.default_rng(seed + 99)
    rows = []
    last = [-1e9]

    def methods(sub: sel.Items, K: int) -> dict:
        """Every method's K records, all computed on the same (sub-)instance."""
        e = np.maximum(sel.marginal(sub), 0.0)
        m = sub.magnitude
        zm = max(m.sum(), 1e-12)
        v3 = e + 0.1 * (e.sum() if e.sum() > 0 else 1.0) * m / zm
        order, gains, final = sel.seq_greedy(sub)
        total = sel.excess(sub) - sel.value(sub, ())
        harmful = (final < -1e-3 * max(total, 1e-300)) & ~np.isin(np.arange(len(m)), order)
        rest = [a for a in np.argsort(-np.where(harmful, -1.0, m), kind="stable")
                if a not in order and not harmful[a]]
        return {"greedy-value": sel.greedy_value(sub, K),
                "seq-greedy": order[:K],
                "fedcast-v4": (order + rest)[:K],
                "fedcast-v3": sel.top_k(v3, K),
                "top-k": sel.top_k(m, K)}

    def probe(t, nodes, coord):
        if t - last[0] < 30.0 or t < 30.0:
            return
        last[0] = t
        C, W = coord.model.centers, coord.model.weights
        for node in nodes:
            slots, dels = node.dirty()
            if len(slots) < 2:
                continue
            it = sel.items(node, t, C, W)
            cand = list(range(len(slots)))
            if len(cand) > MAXC:   # a random sub-problem: the other records stay unsent
                cand = sorted(rng.choice(len(cand), MAXC, replace=False).tolist())
            sub = restrict(it, cand)
            v0 = sel.value(sub, ())
            for K in KS:
                if K >= len(cand):
                    continue
                opt, _ = sel.brute_force(sub, K)
                gain_opt = opt - v0
                if gain_opt <= 1e-12 * max(sel.excess(sub), 1e-12):
                    continue
                row = {"setting": name, "B": B, "seed": seed, "K": K, "n": len(slots)}
                for mth, S in methods(sub, K).items():
                    row[mth] = (sel.value(sub, S) - v0) / gain_opt
                rows.append(row)

    cfg = SimConfig(partition=part, param=B, seed=seed, **BASE)
    run(cfg, ds, probe=probe)
    return rows


def main():
    jobs = [(n, B, s) for n in SETTINGS for B in (5, 20) for s in range(3)]
    with Pool(4) as p:
        rows = [r for rs in p.imap_unordered(job, jobs) for r in rs]
    out = ROOT / "results" / "E15.json"
    out.write_text(json.dumps(rows))
    import pandas as pd
    df = pd.DataFrame(rows)
    M = ["greedy-value", "seq-greedy", "fedcast-v4", "fedcast-v3", "top-k"]
    lines = ["# E15: selection quality vs the brute-force optimum (real node states, FedCAST-v3 runs)", "",
             "Exact selection problems from real node states. Ratio = excess removed by the method's K records / excess removed by the best K records "
             "(1.0 = optimal). 'opt' = share of instances where the method is optimal (ratio > 0.999). "
             f"Nodes with more than {MAXC} pending records give a random {MAXC}-record sub-problem "
             "(the rest stay unsent); every method is computed on the same instance.", "",
             "| Setting | K | instances | greedy-value | opt | seq-greedy | opt | FedCAST-v4 | opt | FedCAST-v3 | opt | top-k | opt |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (name, K), g in df.groupby(["setting", "K"], sort=False):
        cells = []
        for m in M:
            cells += [f"{g[m].mean():.3f}", f"{(g[m] > 0.999).mean():.0%}"]
        lines.append(f"| {name} | {K} | {len(g)} | " + " | ".join(cells) + " |")
    lines += ["", "**All settings**", "", "| K | instances | greedy-value | seq-greedy | FedCAST-v4 | FedCAST-v3 | top-k |", "|---|---|---|---|---|---|---|"]
    for K, g in df.groupby("K"):
        lines.append(f"| {K} | {len(g)} | " + " | ".join(f"{g[m].mean():.3f} ({(g[m] > 0.999).mean():.0%} opt)" for m in M) + " |")
    worst = df[M].min()
    lines += ["", "Worst instance: " + ", ".join(f"{m} {worst[m]:.3f}" for m in M),
              "", "Share of instances where the method makes the server *worse* (ratio < 0): "
              + ", ".join(f"{m} {(df[m] < 0).mean():.1%}" for m in M)]
    (ROOT / "results" / "tables" / "e15_selection.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
