"""
E11: Wall-clock proxy estimation (CORRECTED model).

Baseline for TPG type-2 edge CD: each pair does T FCL calls along the trajectory
(mr-shortcut checks collision at each waypoint pair).

Cascade cost: Tier 1 → Tier 2 → Tier 3 → Narrow-phase, each pair goes as far
as it needs.

Per-call cost estimates (order-of-magnitude for CPU FCL + typical CD):
   FCL narrow-phase mesh-mesh:  ~100 μs (moderate mesh complexity)
   AABB overlap check:          ~0.1 μs
   Kinetic walk step:           ~0.2 μs
   Per-link (9×9) step:         ~8 μs
"""

# Costs (μs)
FCL = 100.0
AABB_CHECK = 0.1
KINETIC_STEP = 0.2
PER_LINK_STEP = 8.0

# Per-pair trajectory average
T_AVG = 100

# From final_survey_sound.py at margin=0
TOTAL = 158
TIER1 = 72
TIER2 = 15
TIER3 = 18
NARROW = 53

# Alt: margin=0.05 (Week 1 default)
TIER1_M05 = 59
TIER2_M05 = 11
TIER3_M05 = 7
NARROW_M05 = 81


def baseline_cost():
    """No Cascade: every pair does T FCL calls."""
    return TOTAL * T_AVG * FCL


def cascade_cost(t1, t2, t3, narrow):
    """Cascade with given breakdown."""
    return (
        TOTAL * AABB_CHECK                              # Tier 1 all pairs
        + (TOTAL - t1) * KINETIC_STEP * T_AVG            # Tier 2 for non-T1 pairs
        + (t3 + narrow) * PER_LINK_STEP * T_AVG          # Tier 3 for non-T2 pairs
        + narrow * T_AVG * FCL                            # Narrow-phase for remaining
    )


def report():
    print("=" * 78)
    print("E11 — Wall-clock Proxy Estimation (158 pair Panda)")
    print("=" * 78)
    print(f"\nAssumed per-call costs:")
    print(f"  FCL narrow-phase:      {FCL:.0f} μs")
    print(f"  AABB overlap check:    {AABB_CHECK:.2f} μs")
    print(f"  Kinetic walk step:     {KINETIC_STEP:.2f} μs")
    print(f"  Per-link (9×9) step:   {PER_LINK_STEP:.1f} μs")
    print(f"  Avg trajectory length: {T_AVG} waypoints")

    baseline = baseline_cost()
    print(f"\n[BASELINE — no Cascade, T FCL calls per pair]:")
    print(f"  {TOTAL} pairs × {T_AVG} × {FCL:.0f}μs = {baseline:.0f} μs = {baseline/1000:.1f} ms")

    for name, (t1, t2, t3, n) in [
        ("margin=0 (max prune)",     (TIER1, TIER2, TIER3, NARROW)),
        ("margin=0.05 (Week 1)",     (TIER1_M05, TIER2_M05, TIER3_M05, NARROW_M05)),
    ]:
        c = cascade_cost(t1, t2, t3, n)
        speedup = baseline / c
        saved_pct = 100 * (baseline - c) / baseline
        print(f"\n[CASCADE @ {name}]:")
        print(f"  Total: {c:.0f} μs = {c/1000:.1f} ms")
        print(f"  Speedup vs baseline: {speedup:.2f}×")
        print(f"  Time saved:          {saved_pct:.1f}%")

    print(f"\n[SENSITIVITY at margin=0 with different FCL costs]:")
    for fcl in [50, 100, 200, 500]:
        b = TOTAL * T_AVG * fcl
        c = (
            TOTAL * AABB_CHECK
            + (TOTAL - TIER1) * KINETIC_STEP * T_AVG
            + (TIER3 + NARROW) * PER_LINK_STEP * T_AVG
            + NARROW * T_AVG * fcl
        )
        print(f"  FCL cost = {fcl}μs → speedup = {b/c:.2f}×  ({100*(b-c)/b:.1f}% saved)")

    print(f"\n[PAPER-READY CLAIM]:")
    speedup_m0 = baseline / cascade_cost(TIER1, TIER2, TIER3, NARROW)
    print(f"  \"Estimated {speedup_m0:.1f}× speedup on TPG type-2 CD phase\"")
    print(f"  (from 158-pair PoC + typical FCL / AABB per-call costs)")
    print(f"  → C++ port + on-hardware measurement (Week 2-5) to verify")

    print("\n" + "=" * 78)


if __name__ == "__main__":
    report()
