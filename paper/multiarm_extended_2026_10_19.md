# mr-shortcut Multi-Arm Events Extended Benchmark · 10/19

**Script**: `code_edit/kinetic_cascade/standalone/bench_multi_arm_events.cpp` (extended env list)
**Fix applied**: `csv_loader.cpp` accept plain `.csv` (not only `.smoothed.csv`); `cascade.cpp` dedupe EventStats struct
**Compile**: `g++ -std=c++17 -O2 panda_fk.cpp csv_loader.cpp cascade.cpp bench_multi_arm_events.cpp -o bench_multi_arm_events`
**Data source**: `/mnt/d/mr-shortcut/mr-shortcut/outputs/cbs/`
**Output**: `/tmp/multiarm_extended.csv`
**Config**: capsule_radius=0.08, margin=0.0, n_links=9, up to 30 trajectories per env, count_all_events=true

## Raw results

```
env,arm_count,n_traj,n_pairs,t2_walks,t2_events,t2_ops,t3_walks,t3_events,t3_ops
panda_two,2,30,30,16,86,304,15,68,23814
panda_two_rod,2,30,30,14,75,354,12,30,26001
panda_three,3,29,87,75,1228,3401,74,504,271836
panda_four,4,30,180,56,265,1387,44,182,88290
panda_four_bins,4,29,174,50,150,1028,32,91,53622
```

## Derived · events per walk

| Env | arms | n_traj | n_pairs | T2 ev./walk | T3 ev./walk |
|---|---|---|---|---|---|
| panda_two        | 2 | 30 | 30  | 86 / 16  = **5.38** | 68 / 15  = **4.53** |
| panda_two_rod    | 2 | 30 | 30  | 75 / 14  = **5.36** | 30 / 12  = **2.50** |
| panda_three      | 3 | 29 | 87  | 1228 / 75 = **16.37** | 504 / 74 = **6.81** |
| panda_four       | 4 | 30 | 180 | 265 / 56 = **4.73** | 182 / 44 = **4.14** |
| panda_four_bins  | 4 | 29 | 174 | 150 / 50 = **3.00** | 91 / 32  = **2.84** |

## Key observations

1. **Monotone T1 scaling with arm count** · 2-arm 3.3-12%, 3-arm 9.2%, 4-arm 41-75%. Clean story.
2. **T2 non-monotone with arm count** · panda_three has highest T2 ev./walk (16.37) because 3-arm trajectories are longer and setup is tightly packed (central line placement). 4-arm setups actually see fewer T2 events per pair because high T1 prunes many pairs before T2.
3. **T3 consistent small** · 2.5-6.8 across all 5 envs, confirming geometric redundancy claim.
4. **panda_four_bins** has smallest T2 (3.00) AND T3 (2.84), consistent with 75.3% T1 prune (most pairs eliminated upstream).

## Previous data discrepancy (noted but not used)

`multi_arm_summary.csv` (older) had different numbers (panda_two T2=16.34, panda_four T2=7.75). The current measurement is from a fresh re-run with consistent code/stride, so we use the new numbers in the paper table. Pattern (panda_three largest, 4-arm smallest due to dispersion) matches both runs qualitatively.

## dual_gp4 note

Script skipped dual_gp4 because `get_base_placement` in `panda_fk.cpp` does not support GP4 (requires separate FK). T1% from `dual_gp4_survey.csv` (156 pairs, 48.1% prune) is still reported in text. T2/T3 events for GP4 is listed in Future Work.
