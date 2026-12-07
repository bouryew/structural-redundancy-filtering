# VAMP-MR vs VAMP-MR + 3-Tier Filter · 10/15 嚴謹 benchmark

**Container**: mr_shortcut1 (same hardware as 7/22 measurements)
**Binary**: /usr/local/bin/mr_planner_core_plan (with KDS integration patched into tpg.cpp)
**Config switch**: env vars `KDS_ENABLED=1`, `VAMP_KDS_ENV=<env>`
**Script**: /tmp/kds_bench/fair_benchmark_kds_integrated.py
**Settings**: planning_time=5s, shortcut_time=5s, 1 seed per scene
**Output**: /tmp/fair_bench_kds_integrated/summary.csv

## Raw numbers (ms)

| # | Env | Task | VAMP | KDS runtime | KDS precompute | Speedup (runtime) | Speedup (end-to-end) |
|---|---|---|---|---|---|---|---|
| 1 | panda_two | coop_down_coop_up | 8.39 | 5.80 | 1.01 | **1.45×** | 1.23× |
| 2 | dual_gp4 | left_forward_left_push | 10.36 | 2.76 | 1.31 | **3.75×** | 2.54× |
| 3 | panda_three | ready_pose_wall1_pose | 57.95 | 60.41 | 29.93 | 0.96× | **0.64×** |
| 4 | panda_three | wall1_pose_shelf_0 | FAIL | FAIL | - | - | - |
| 5 | panda_four_bins | up_four_bins_1 | 66.54 | 53.09 | 22.97 | 1.25× | 0.88× |
| 6 | panda_four_bins | four_bins_1_four_bins_2 | 142.47 | 83.72 | 43.51 | **1.70×** | 1.12× |
| 7 | panda_four_bins | four_bins_2_three_bins_1 | 80.55 | 63.98 | 24.44 | 1.26× | 0.91× |
| 8 | panda_four | ready_down | 16.41 | 14.76 | 8.56 | 1.11× | 0.70× |
| 9 | panda_four | down_front | FAIL | FAIL | - | - | - |

## Pooled (7 successful scenes)

- **Runtime only**: VAMP 382.7 ms → KDS 284.5 ms = **1.35× speedup (+35%)**
- **End-to-end (incl. precompute)**: KDS total 416.2 ms vs VAMP 382.7 ms = **0.92× (−8%, slowdown)**
- Precompute sum: 131.7 ms (~32% of KDS end-to-end budget)

## Honest takeaways

1. **Orthogonality claim holds algorithmically** — on 5/7 scenes the filter prunes work SIMD was still doing, netting runtime speedup.
2. **Precompute is the dominant cost** on short episodes; filter is a net win only when precompute amortizes across many TPG queries (e.g., long trajectories, repeated re-planning, LEGO-style assembly with many activities).
3. **panda_three ready_pose_wall1_pose is a clear loss** (0.96× runtime, 0.64× end-to-end) — precompute 30 ms exceeds the pair's inherent CD budget. This matches earlier observation that T3 can regress on tasks with low collision density.
4. **2 FAIL scenes** (wall1_pose_shelf_0, down_front) failed under both configs → planner infeasibility at 5s, not a filter issue.

## Comparison to previous "+29%" claim

Previous Intro claimed "+29% VAMP-MR orthogonality". Investigation (vamp_sota_comparison_2026_07_22.csv) showed:
- VAMP sum 445 ms, KDS runtime 379 ms = +17.5% runtime
- With precompute: -19.7% (slowdown)
- The "+29%" number came from a mis-paired "baseline 490 ms" that did not match CSV

Today's rigorous re-run with same hardware, patched binary, env-var-switched configs gives +35% runtime / -8% end-to-end. **Both measurements agree directionally**: speedup exists in the runtime-only decomposition, but precompute eats it on short episodes.

## §4.6 writing decision

- Keep APEX-MR 3.86× / 78% claim as-is (long trajectories, precompute amortizes)
- Add VAMP-MR as "composition with SIMD baselines" paragraph with honest numbers
- Note in §5 Limitations: filter is net-neutral or slight loss on sub-second planning episodes under SIMD baselines; the regime where it wins is long/repeated TPG queries
