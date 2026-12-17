# FedCAST: Budget-Aware Federated Stream Clustering over Apache Kafka

*Stream Processing Analytics project.* Non-IID edge streams, network constraints, a hard byte budget, and Apache Kafka as the backbone.

Edge nodes summarise their local streams as time-decayed micro-clusters. Each node decides **when an update is worth its network cost** and **which parts to send**, using a staleness score that provably bounds the server's clustering error. A budget controller guarantees that no node exceeds its byte budget. A Kafka-backed coordinator rebuilds the global clustering, survives crashes with exactly-once state, and broadcasts the model back.

## Headline results (FedCAST-v4)

The main finding: **the value of an update has an exact closed form.** For a server centre ĉ, the staleness excess cost is ‖ΔLS − ΔN·ĉ‖²/N. The value of a *set* of records decomposes into marginal values plus a pairwise interaction, so a node can choose what to send near-optimally. Magnitude ranking provably cannot (Propositions 3–4 in the paper).

| Result | FedCAST-v4 |
|---|---|
| Selection vs brute-force optimum (E15, 10,311 real node states) | optimal in 96–100 % of instances, ≥ 99 % of the best error reduction; **top-k makes the server worse in 19 %** |
| vs top-k magnitude, drifting/evolving/natural streams (E19, 200 pairs) | better in **82.5 %**, p = 1.2×10⁻¹⁸ (naturally drifting real data: 87 %) |
| vs top-k, static streams | tie (40 %, p = 0.65) |
| vs FedCAST-v3 (non-stationary) | better in 70.5 %, p = 4×10⁻¹⁰ |
| High-dimensional streams, d = 64 / 256 (E16) | better than top-k in 88 % of pairs, p = 5×10⁻¹¹; at d = 256: 1.002 vs 1.727 at the same bytes |
| 100 edge nodes (E17) | better than top-k in 100 % of 40 pairs, p = 9×10⁻¹³ |
| NSL-KDD attack-detection F1 (E18) | 0.90 vs top-k 0.79 at the tightest budget; all methods reach 0.89–0.92 with more bytes |
| Kafka (K1–K4, v4) | coordinator SIGKILL → restored in 1.11 s, state identical to a never-failed shadow; broker down 22 s → 0 of 758 updates lost; 30–38 ms median latency at 5–50 nodes; 765 MB total RAM; byte estimate 1.5–7 % conservative |
| Container deployment (D1, 10 edge containers, kernel bandwidth caps) | Intel Lab: 1.075 with 34 kB vs top-k 1.188, Periodic-Δ 2.547; SynDrift: 1.005 with 33 kB vs top-k 1.019 |

Where FedCAST does **not** win:
- On static streams, top-k magnitude is equally good.
- On budget-matched rank tests (Friedman over 31 blocks), v4 ranks first (1.77), but within the critical difference of top-k (2.16) and v3 (2.35). The significant wins come from the paired tests.
- k-FED is cheaper at the very lowest budgets on Gas, Letter and static Pen-Digits.
- Negative results are reported in the paper and in [`docs/04_novelty_and_critique.md`](docs/04_novelty_and_critique.md).

```
edge nodes ──(prioritised CF deltas, only when worth it)──► Kafka fsc.summaries ──► coordinator
    ▲                                                                                 │
    └────────────── fsc.global (compacted: latest global model) ◄─────────────────────┤
                    fsc.snapshots (compacted changelog: crash recovery) ◄──────────────┘
```

| | |
|---|---|
| 📄 **Paper (IEEE format, current)** | [`paper/ieee/main.pdf`](paper/ieee/main.pdf) · source [`paper/ieee/main.tex`](paper/ieee/main.tex) |
| 📈 **Interactive results dashboard** | [`frontend/`](frontend/) — run `fedcast dashboard` and open http://localhost:8000 |
| 📄 Earlier v1 draft (Elsevier format, superseded) | [`paper/main.pdf`](paper/main.pdf) |
| 🧠 Why this stack / these features / the alternatives | [`docs/03_design_rationale.md`](docs/03_design_rationale.md) |
| 🔍 Brutally honest novelty assessment, rounds 1–3 (E9–E20) | [`docs/04_novelty_and_critique.md`](docs/04_novelty_and_critique.md) |
| 📘 Project summary with flowcharts | [`docs/Project_Summary.pdf`](docs/Project_Summary.pdf) |
| 🔬 Research proposal, roadmap | [`docs/00_research_proposal.md`](docs/00_research_proposal.md), [`docs/01_roadmap.md`](docs/01_roadmap.md) |
| 💻 Low-memory laptop setup (under 1 GB RAM) | [`docs/02_low_memory_setup.md`](docs/02_low_memory_setup.md) |
| 📊 Results tables | [`results/tables/`](results/tables/) |

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .                       # installs the `fedcast` command

# 1) Kafka: no Docker (macOS / Windows-WSL2 / Linux, needs Java 17+) ...
scripts/kafka_native.sh start
#    ... or Docker (Linux)
docker compose -f docker/docker-compose.yml up -d

# 2) Live demo on real Kafka: coordinator + 10 edge nodes, FedCAST with 20 B/s per node
fedcast demo --dataset syndrift --method fedcast --param 10 --rank v4 --quant --overflow --duration 300 --speed 10

# 3) One simulated run (no Kafka needed), e.g. the Periodic baseline
fedcast sim --dataset pendigits --method periodic --param 60
```

Run the processes separately (for example on different machines):
```bash
fedcast reset-topics
fedcast coordinator --dataset syndrift
fedcast edges --dataset syndrift --method fedcast --param 20 --speed 10
```

**Recommended configuration (FedCAST-v4):** `--method fedcast --rank v4 --quant --overflow`. It selects records by sequential exact value, never sends a harmful record, uses 8-bit deltas with error feedback, and sends when the token bucket would otherwise overflow (use-it-or-lose-it). `--rank lloyd+` is FedCAST-v3.

Methods: `fedcast` (param = bytes/s per node), `periodic` / `pdelta` / `kfed` (param = period in s), `change` (ε), `norm` (relative δ), `naive`, `raw`.
Datasets: `syndrift` (and high-dimensional `syndrift-d64`, `syndrift-d256`), `nslkdd`, `shuttle`, `pendigits`, `letter`, and naturally drifting real streams `gas` (Gas Sensor Drift, 36 months), `covtype` (CoverType in original order) and `intel` (Intel Berkeley Lab, naturally partitioned by sensor mote; use `--partition natural`). All are downloaded automatically from GitHub mirrors into `data/raw/`.

## Reproduce the paper

```bash
python -m pytest                                   # unit tests (incl. numerical checks of the propositions)
python experiments/run.py E1 E2 E3 E4 E5 E6 E7 E8 E9 E10 E11 E12 E13 E14 E16 E17 E18 E19 E20   # resumable
python experiments/e15_selection.py                # E15: selection vs brute-force optimum
python experiments/kafka_experiments.py            # real-Kafka systems experiments K1-K4 (needs a broker;
                                                   #   with Docker: KAFKA_CONTAINER=spa-kafka)
python experiments/deploy_containers.py            # D1: one container per edge node, tc-tbf bandwidth caps (needs Docker + root)
python experiments/analyze.py                      # figures -> paper/figures, tables -> results/tables
python experiments/export_frontend.py              # data for the dashboard -> frontend/data/results.json
cd paper/ieee && latexmk -pdf main.tex             # the IEEE paper
```

| Experiment | Question |
|---|---|
| E1 | Cost-quality Pareto fronts, budget-matched comparison, Friedman/Nemenyi + Wilcoxon (RQ1) |
| E2 | Degree of non-IID: IID → Dirichlet → cluster-exclusive nodes (RQ2) |
| E3 | Drift: emerging clusters and class-rotation drift, detection delay (RQ3) |
| E4 | Heterogeneous links, outages, link-price awareness (RQ4) |
| E5 / E6 | Ablations / sensitivity |
| E7, K4 | Scalability (simulated / real Kafka) (RQ5) |
| E8 | Real, naturally drifting streams (Gas, CoverType, Intel Lab) |
| E9–E11 | Critique round 1: stronger baselines (top-k with error feedback, event-triggered), robustness checks |
| E12 | Exact-value (Lloyd) ranking vs magnitude ranking, float32 |
| E13 | 8-bit quantized deltas, budget-adaptive resolution, multi-resolution (negative results included) |
| E14 | **FedCAST-v3** (lloyd+ ranking, 8-bit, use-it-or-lose-it) vs top-k 8-bit, Periodic-Δ, k-FED: paired Wilcoxon + CD diagram |
| K1–K3 | Byte accounting vs Kafka stats, coordinator SIGKILL recovery, broker restart |
| E15 | Selection quality vs the brute-force optimum on 10,311 real node states |
| E16 / E17 | High-dimensional streams (d = 64, 256) / 100 edge nodes |
| E18 | NSL-KDD attack-detection F1 (task metric), static and evolving |
| E19 | **FedCAST-v4** vs v3, top-k, Periodic-Δ, k-FED on E14's 12 settings |
| E20 | Drift timeline for the dashboard (ARI over time) |
| D1 | Multi-container deployment: 10 edge containers on LAN / WAN / cellular / poor links, results in `results/deploy/` |
| D2 | Shared-drift diagnostic (redundancy-aware sending tested and rejected) |

## Code layout
```
src/fedcast/
  microcluster.py   time-decayed CF micro-clusters (CluStream/DenStream family), exact NN cache
  codec.py          fixed binary wire format (exact sizes known before encoding)
  node.py           edge node: local model + exact copy of the server view
  policies.py       FedCAST (v1-v4 ranking, prioritised deltas, dual ascent, token bucket) + baselines
  selection.py      exact value of a set of records, brute-force optimum, sequential greedy
  macro.py          CF cost, weighted k-means++ / Lloyd, swap local search
  coordinator.py    exactly-once delta application, staleness decay, aggregation
  netem.py          in-app network emulator (delay, jitter, loss + retransmit, bandwidth, outages)
  sim.py            deterministic discrete-event simulator (same classes as the Kafka runtime)
  kafka_runtime.py  real Kafka edge process and coordinator with changelog recovery
  data.py, partition.py, metrics.py, cli.py
experiments/        run.py (E1-E20), e15_selection.py, kafka_experiments.py (K1-K4), deploy_containers.py (D1),
                    analyze.py, export_frontend.py
frontend/           results dashboard (static HTML + data/results.json; `fedcast dashboard`)
paper/ieee/         IEEE-format paper (main.tex, references.bib, main.pdf)
paper/              v1 Elsevier draft, shared figures (paper/figures)
docker/, scripts/   Kafka (Docker or native, under 1 GB RAM), Dockerfile.fedcast for container deployment
```
