# Scaling Study v2 · Rigorous Multi-Seed Benchmark · 10/19

**Script**: `code_edit/kinetic_cascade/standalone/bench_scaling_v2.cpp`
**Compile**: `g++ -std=c++17 -O2 panda_fk.cpp csv_loader.cpp cascade.cpp bench_scaling_v2.cpp -o bench_scaling_v2`
**Run**: `./bench_scaling_v2 50 100`
**Output**: `/tmp/scaling_v2.csv`

## Improvements over v1

1. **3 seeds** (42, 1337, 2024) per N → mean ± std error bars
2. **50 trials × T=100 waypoints** (vs v1: 20 trials × T=20)
3. **FCL call reduction metric** · baseline (all waypoint pairs) vs filter (only post-cascade narrow fires)
4. **Wall-clock timing** · precompute + per-pair query in μs
5. **N extended to 16** (v1 topped at 8)
6. **Pair count explicit** (clarifies $\binom{N}{2}$)

## Mean ± std summary

| N | Pairs | CD red % | T1 % | T2 ev/walk | T3 ev/walk | Precomp (ms) | μs/pair |
|---|---|---|---|---|---|---|---|
| 2  |   1 | 90.7±5.0 | 74.0±6.0 | 13.02±3.71 |  6.93±1.30 |  5.24 |  4.2 |
| 3  |   3 | 89.1±0.8 | 52.4±5.8 | 14.46±2.59 |  5.79±0.91 |  7.84 |  9.0 |
| 4  |   6 | 76.4±1.9 | 40.3±2.0 | 19.84±0.48 |  8.71±0.72 | 10.32 | 12.9 |
| 6  |  15 | 69.2±0.9 | 36.6±2.1 | 30.07±0.56 | 15.68±0.10 | 15.68 | 15.5 |
| 8  |  28 | 65.9±0.5 | 34.1±1.7 | 34.02±0.38 | 20.36±0.47 | 22.11 | 16.2 |
| 12 |  66 | 63.6±1.0 | 33.2±1.7 | 38.26±0.29 | 22.75±0.60 | 36.75 | 18.0 |
| 16 | 120 | 62.1±0.6 | 32.6±1.4 | 40.90±0.04 | 23.93±0.25 | 52.65 | 19.6 |

## Headline findings

1. **CD-call reduction stays majority (62-91%) across N=2 to N=16** · the central scaling claim
2. **T1 prune stabilizes ~33% for N ≥ 4** · spatial dispersion continues to help even in dense configurations
3. **T2/T3 events per walk grow with N but bounded** · ~41 (T2) and ~24 (T3) at N=16
4. **Precompute near-linear in N** · 10× growth for 8× arms (sub-quadratic despite $\binom{N}{2}$ pair count)
5. **Query < 20 μs/pair throughout** · filter query cost per pair stays bounded
6. **Low std across seeds** (mostly < 2%) · results reproducible

## Honest caveats (disclosed in paper)

1. **Synthetic trajectories** · random joint-space linear interp, not real planner output
2. **Random configurations** · uniform placement on circle, not realistic coordinated task geometry
3. **No end-to-end planning** · measures filter workload only, not full planning pipeline
4. **Panda arms only** · GP4 and other arm types not covered at scale

## Interpretation for §4.5

Table~\ref{tab:scaling} supports the claim: filter effectiveness **gracefully degrades** with N (not cliff-off), remains majority (>60%) at N=16, and per-pair work stays bounded. The paper is explicit that this is filter workload scaling, not planner scaling.
