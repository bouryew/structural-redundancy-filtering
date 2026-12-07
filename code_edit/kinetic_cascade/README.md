# Kinetic Cascade C++ Scaffold (7/03)

**Status**: ✅ Header + skeleton .cpp drafted, NOT compiled yet.  
**Purpose**: Prep for Week 2-5 C++ port after 7/10 老師 direction.

---

## Files

| File | Purpose | Lines |
|------|---------|-------|
| `kinetic_cascade.h` | Public API + config struct | ~200 |
| `kinetic_cascade.cpp` | Implementation skeleton | ~250 |
| `README.md` | This file | — |

---

## What's here

### API (kinetic_cascade.h)
```cpp
namespace tpg::cascade {
    struct KineticCascadeConfig { ... };   // ROS-param loadable
    struct AABB { ... overlaps() };         // Tier 1 primitive
    struct ActivityGeometry { ... };        // per-activity precomputed
    struct CascadeStats { ... };            // atomic counters

    CascadeResult cascade_filter(geo_i, geo_j, cfg, &stats);
}
```

### Implementation (kinetic_cascade.cpp)
- `compute_activity_geometry()` — Python `compute_link_positions_traj` 對應
- `segment_overlap_analytical()` — Python `analytical_event.py` 對應
- `kinetic_walk_whole()` — Python `event_kds.py::kinetic_walk` 對應
- `kinetic_walk_per_link()` — Python `event_kds.py::per_link_kinetic_walk` 對應
- `cascade_filter()` — main 3-Tier logic

---

## Integration point in adg.cpp

Around line 720-732 (existing Tier 1 block):
```cpp
// BEFORE (existing):
if (aabb_enabled) {
    TaskAABB box_i = computeActivityAABB(...);
    TaskAABB box_j = computeActivityAABB(...);
    if (!box_i.overlaps(box_j, aabb_margin)) {
        box_filtered_pairs_.fetch_add(1);
        continue;
    }
}

// AFTER (with Cascade):
if (cascade_cfg.enabled) {
    auto res = tpg::cascade::cascade_filter(
        geo_cache[i][act_i_idx],
        geo_cache[j][act_j_idx],
        cascade_cfg, &cascade_stats);
    if (res != tpg::cascade::CascadeResult::FIRE_NARROW) {
        box_filtered_pairs_.fetch_add(1);
        continue;
    }
}
```

Plus **geometry precomputation** BEFORE the pair loop:
```cpp
// Once per activity, cache all 3-Tier geometry
std::vector<std::vector<tpg::cascade::ActivityGeometry>> geo_cache(N_robots);
for each robot r, activity a:
    geo_cache[r][a] = compute_activity_geometry(
        act_start_node, act_end_node, instance, cascade_cfg);
```

---

## Next steps (Week 2-5)

- [ ] Add `kinetic_cascade.cpp` to CMakeLists.txt
- [ ] Modify `adg.cpp` around line 720-732 to call Cascade
- [ ] Add ROS params: `cascade_enabled`, `cascade_margin`, `capsule_radius`
- [ ] Build: `catkin_make` (dependent on user's local ROS env)
- [ ] Run panda_three shelf_0_wall_2 task, check `cascade_stats.log_summary()`
- [ ] Compare filter rate against Python PoC (should match ~66.5%)
- [ ] Measure wall-clock: baseline vs cascade
- [ ] Iterate

---

## Design decisions (why this shape)

### 1. Precompute geometry ONCE per activity
Python PoC benefits from TPG's trajectory immutability (Slide 2.5 Q1).
C++ 版 keeps this: `compute_activity_geometry` runs once,
`cascade_filter` runs O(pairs).

### 2. Cascade is optional per-Tier
`tier1_static_enabled`, `tier2_kinetic_enabled`, `tier3_per_link_enabled`
are 3 independent flags. Allows ablation (matches E15 ablation experiment).

### 3. All Tiers share the same margin parameter
Simplifies config (matches Python PoC E10 sweep).
If needed later, split into per-Tier margins.

### 4. Capsule radius inflation baked into geometry
Compute-time (once), not per-check. Matches E7 v2/v3 sound design.

### 5. Stats via std::atomic (thread-safe like existing code)
mr-shortcut uses parallelism (`config_.parallel`), so counters
must be atomic. Matches existing `box_filtered_pairs_` pattern.

---

## Caveats (老實列)

- **Not compiled yet** — likely typos, may fail first build
- **Analytical event solver** is O(1) per segment but assumes linear
  AABB interpolation (Python PoC E6 verified sound at 100ms density)
- **Per-link n_links=9** hardcoded for Panda; other robots need config
- **Time axis** hardcoded to 0.1s/waypoint; should read from
  actual trajectory dt
- **Thread safety** for `ActivityGeometry` cache: precompute once
  before pair loop, then read-only

---

## Reference: Python PoC location

```
D:\APEX-MR\experiments\kds_prototype\src\
  aabb.py                 → this file's AABB struct
  event_kds.py            → kinetic_walk_whole/per_link
  analytical_event.py    → segment_overlap_analytical
  soundness_check_v3.py  → inflated_static_aabb, per_link_aabb_traj
  ablation_scaling.py    → cascade_prunes → cascade_filter
```
