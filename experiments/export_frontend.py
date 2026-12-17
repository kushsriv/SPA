"""Export the results the showcase frontend needs into frontend/data/results.json.

  python experiments/export_frontend.py

Reads results/*.jsonl, results/*.json and results/tables/*.json (run the experiments and
experiments/analyze.py first). Everything shown on the page comes from this one file.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
import analyze as A  # noqa: E402

RES, TAB = ROOT / "results", ROOT / "results" / "tables"
OUT = ROOT / "frontend" / "data" / "results.json"
TAGS = ["fedcast-v4", "fedcast-v3", "topk-q", "pdelta-q", "kfed-q"]
FAMILY_ORDER = ["drifting", "natural", "evolving", "static"]


def jload(p: Path, default=None):
    return json.loads(p.read_text()) if p.exists() else default


def r3(x):
    return None if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))) else round(float(x), 4)


def main_settings():
    """Cost-vs-bytes curves for the 12 main settings (E13 baselines + E14 v3 + E19 v4)."""
    rows = A.load("E13") + A.load("E14") + A.load("E19")
    ref = A.raw_ssq(rows)

    def family(r):
        pt = r["config"]["partition"]
        if pt.startswith("evolve"):
            return "evolving"
        if r["dataset"] in ("gas", "covtype", "intel"):
            return "natural"
        return "drifting" if r["dataset"] == "syndrift" else "static"
    acc = defaultdict(lambda: defaultdict(list))
    rawb = defaultdict(list)
    for r in rows:
        key = (family(r), r["dataset"])
        if r["tag"] == "raw":
            rawb[key].append(r["bytes_up"])
        elif r["tag"] in TAGS:
            acc[key][(r["tag"], r["config"]["param"])].append((r["bytes_up"], A.ratio(r, ref)))
    out = []
    for (fam, ds) in sorted(acc, key=lambda k: (FAMILY_ORDER.index(k[0]), A.DS_ORDER.index(k[1]))):
        curves = {}
        for (tag, prm), v in acc[(fam, ds)].items():
            curves.setdefault(tag, []).append([r3(np.mean([x[0] for x in v]) / 1e3), r3(np.mean([x[1] for x in v])),
                                               r3(np.std([x[1] for x in v])), len(v), prm])
        for t in curves:
            curves[t].sort(key=lambda x: x[0])
        out.append({"id": f"{fam}-{ds}", "family": fam, "dataset": A.DS_LABEL.get(ds, ds),
                    "raw_kB": r3(np.mean(rawb[(fam, ds)]) / 1e3) if rawb[(fam, ds)] else None, "curves": curves})
    return out


def suites():
    out = {}
    for name, title in [("E16", "High-dimensional streams"), ("E17", "100 edge nodes"),
                        ("E18", "NSL-KDD attack detection")]:
        t = jload(TAB / f"{name}.json")
        if not t:
            continue
        settings = []
        for st, d in t["settings"].items():
            settings.append({"label": st, "raw_kB": r3((d.get("raw_bytes") or float("nan")) / 1e3),
                             "curves": {tag: [[r3(x[1] / 1e3), r3(x[2]), r3(x[3]), x[0]] for x in d.get(tag, [])]
                                        for tag in TAGS}})
        out[name] = {"title": title, "settings": settings, "paired": t.get("paired", {})}
    return out


def selection():
    rows = jload(RES / "E15.json", [])
    if not rows:
        return None
    M = ["fedcast-v4", "fedcast-v3", "top-k"]
    out = {"by_k": [], "by_setting": [], "n": len(rows)}
    for K in sorted({r["K"] for r in rows}):
        g = [r for r in rows if r["K"] == K]
        out["by_k"].append({"K": K, "n": len(g), **{m: {"mean": r3(np.mean([r[m] for r in g])),
                                                        "median": r3(np.median([r[m] for r in g])),
                                                        "opt": r3(np.mean([r[m] > 0.999 for r in g])),
                                                        "harm": r3(np.mean([r[m] < 0 for r in g]))} for m in M}})
    for st in dict.fromkeys(r["setting"] for r in rows):
        g = [r for r in rows if r["setting"] == st and r["K"] == 4]
        out["by_setting"].append({"setting": st, **{m: r3(np.median([r[m] for r in g])) for m in M},
                                  **{m + "_opt": r3(np.mean([r[m] > 0.999 for r in g])) for m in M}})
    return out


def drift():
    rows = A.load("E20")
    if not rows:
        return None
    ser = defaultdict(list)
    for r in rows:
        ser[r["tag"]].append({round(e["t"]): e["ari"] for e in r["series"]})
    out = {}
    for tag, runs in ser.items():
        ts = sorted(set.intersection(*[set(x) for x in runs]))
        out[tag] = [[t, r3(np.mean([x[t] for x in runs]))] for t in ts]
    kb = defaultdict(list)
    for r in rows:
        kb[r["tag"]].append(r["bytes_up"] / 1e3)
    return {"series": out, "kB": {t: r3(np.mean(v)) for t, v in kb.items()},
            "events": [{"t": 105, "label": "new cluster"}, {"t": 150, "label": "cluster vanishes"},
                       {"t": 195, "label": "new cluster"}]}


def systems():
    k1 = jload(RES / "kafka_K1_bytes.json", [])
    k4 = jload(RES / "kafka_K4_scale.json", [])
    dep = []
    for f in sorted((RES / "deploy").glob("*.json")):
        d = json.loads(f.read_text())
        dep.append({"run": d["run_id"], "dataset": d["dataset"], "method": d["method"], "extra": d["extra"],
                    "kB": r3(d["bytes_up_estimate"] / 1e3), "cost_ratio": r3(d["quality"]["cost_ratio"]),
                    "msgs": d["msgs_up"], "errors": d["delivery_errors"],
                    "p50_ms": r3(d["coordinator"]["e2e_ms_p50"]),
                    "mem_mb": r3(sum(d["memory_mb"].values()))})
    return {"k1": [{"method": x["method"], "param": x["param"], "estimate": x["bytes_up_estimate"],
                    "kafka": x["kafka_txmsg_bytes"]} for x in k1],
            "k2": jload(RES / "kafka_K2_crash.json"), "k3": jload(RES / "kafka_K3_broker_restart.json"),
            "k4": [{k: r3(v) if isinstance(v, float) else v for k, v in x.items()} for x in k4],
            "deploy": dep}


def main():
    main_tab = jload(TAB / "E19_v4.json") or {}
    v3_tab = jload(TAB / "E14_v3.json") or {}
    try:
        commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True,
                                text=True).stdout.strip()
    except OSError:
        commit = ""
    data = {"generated": date.today().isoformat(), "commit": commit,
            "labels": {"fedcast-v4": "FedCAST-v4", "fedcast-v3": "FedCAST-v3", "topk-q": "Top-k magnitude",
                       "pdelta-q": "Periodic-Δ", "kfed-q": "k-FED", "raw": "Centralized-Raw"},
            "paired": {k: v for k, v in main_tab.items() if k.startswith("paired")},
            "friedman": main_tab.get("friedman"), "friedman_v3": v3_tab.get("friedman"),
            "settings": main_settings(), "suites": suites(), "selection": selection(), "drift": drift(),
            "systems": systems(), "shared_drift": (TAB / "d2_shared_drift.md").read_text()
            if (TAB / "d2_shared_drift.md").exists() else ""}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    main()
