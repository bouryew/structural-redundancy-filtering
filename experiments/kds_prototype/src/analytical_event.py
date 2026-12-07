"""
E6: Analytical AABB(t) event time solver — TRUE KDS, not discrete waypoints.

Given two arm trajectories with piecewise-linear AABB(t), analytically compute
the EARLIEST time t* in [0, T] where AABB_A(t*) ∩ AABB_B(t*) ≠ ∅.

Math:
  Each AABB coordinate varies linearly between waypoints i and i+1:
    coord(t) = coord_i + (coord_{i+1} - coord_i) * s
    where s = (t - t_i) / dt ∈ [0, 1]

  3D AABB overlap iff on each axis:
    A_max(t) >= B_min(t)  AND  B_max(t) >= A_min(t)

  Each condition is a linear inequality in s. Solve for the overlap
  interval on each axis, then intersect across 3 axes.

Comparison with waypoint-discrete PoC:
  Discrete PoC only checks at waypoints i.
  Analytical solver detects overlaps that happen BETWEEN waypoints
  (which discrete would miss → discrete is unsafe on those).
"""

import numpy as np
from aabb import AABB, load_trajectory, compute_link_positions_traj, per_waypoint_aabb


def _solve_geq_zero(d_start, d_end):
    """
    Given linear function delta(s) = d_start + (d_end - d_start) * s for s ∈ [0, 1],
    return the sub-interval of [0, 1] where delta(s) >= 0, or None if empty.

    Returns (s_lo, s_hi) or None.
    """
    if d_start >= 0 and d_end >= 0:
        return (0.0, 1.0)
    if d_start < 0 and d_end < 0:
        return None
    # Linear function crosses zero exactly once at s_cross
    s_cross = d_start / (d_start - d_end)
    if d_start >= 0:
        # delta positive at start, negative at end → [0, s_cross]
        return (0.0, s_cross)
    else:
        # delta negative at start, positive at end → [s_cross, 1]
        return (s_cross, 1.0)


def _interval_intersect(a, b):
    """Intersect two intervals [a_lo, a_hi] and [b_lo, b_hi]. Returns interval or None."""
    if a is None or b is None:
        return None
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    if lo > hi:
        return None
    return (lo, hi)


def segment_overlap_time(A_i, A_j, B_i, B_j):
    """
    For two AABBs A(s) and B(s) both linearly interpolated between s=0 (at t_i) and s=1 (at t_{i+1}),
    compute the sub-interval of [0, 1] where they overlap in 3D.

    Args:
        A_i, A_j: AABB at s=0 and s=1 for arm A
        B_i, B_j: AABB at s=0 and s=1 for arm B

    Returns:
        (s_lo, s_hi) or None
    """
    interval = (0.0, 1.0)
    for axis in ["x", "y", "z"]:
        A_lo_i = getattr(A_i, f"{axis}min");  A_lo_j = getattr(A_j, f"{axis}min")
        A_hi_i = getattr(A_i, f"{axis}max");  A_hi_j = getattr(A_j, f"{axis}max")
        B_lo_i = getattr(B_i, f"{axis}min");  B_lo_j = getattr(B_j, f"{axis}min")
        B_hi_i = getattr(B_i, f"{axis}max");  B_hi_j = getattr(B_j, f"{axis}max")

        # Condition 1: A_hi(s) >= B_lo(s)  →  (A_hi - B_lo)(s) >= 0
        d1_start = A_hi_i - B_lo_i
        d1_end   = A_hi_j - B_lo_j
        int1 = _solve_geq_zero(d1_start, d1_end)

        # Condition 2: B_hi(s) >= A_lo(s)
        d2_start = B_hi_i - A_lo_i
        d2_end   = B_hi_j - A_lo_j
        int2 = _solve_geq_zero(d2_start, d2_end)

        axis_overlap = _interval_intersect(int1, int2)
        interval = _interval_intersect(interval, axis_overlap)
        if interval is None:
            return None
    return interval


def analytical_first_event(boxes_A, times_A, boxes_B, times_B):
    """
    Find earliest t* in [max(t_A[0], t_B[0]), min(t_A[-1], t_B[-1])] where
    AABB_A(t*) ∩ AABB_B(t*) ≠ ∅.

    Assumes times_A == times_B (mr-shortcut trajectories share time grid).

    Returns:
        dict with:
          n_ops: number of segment overlap tests performed
          n_events: number of segments containing overlap
          first_event_time: earliest t or None
          event_intervals: list of (t_lo, t_hi) global time intervals with overlap
    """
    assert len(boxes_A) == len(times_A), "boxes_A and times_A must match"
    assert len(boxes_B) == len(times_B), "boxes_B and times_B must match"
    assert len(times_A) == len(times_B), "For mr-shortcut, both trajectories share time grid"

    n = len(times_A)
    if n < 2:
        return {"n_ops": 0, "n_events": 0, "first_event_time": None, "event_intervals": []}

    n_ops = 0
    n_events = 0
    first = None
    intervals = []
    for i in range(n - 1):
        n_ops += 1
        dt = times_A[i+1] - times_A[i]
        interval_s = segment_overlap_time(boxes_A[i], boxes_A[i+1],
                                          boxes_B[i], boxes_B[i+1])
        if interval_s is not None:
            n_events += 1
            t_lo = times_A[i] + interval_s[0] * dt
            t_hi = times_A[i] + interval_s[1] * dt
            intervals.append((t_lo, t_hi))
            if first is None or t_lo < first:
                first = t_lo

    return {
        "n_ops": n_ops,
        "n_events": n_events,
        "first_event_time": first,
        "event_intervals": intervals,
    }


# ---------------------------------------------------------------------
# Comparison with discrete PoC
# ---------------------------------------------------------------------
def compare_discrete_vs_analytical(boxes_A, boxes_B, times):
    """
    For a single pair, run both discrete-waypoint and analytical-segment methods
    and return comparison.
    """
    n = len(times)

    # Discrete PoC method
    discrete_events = 0
    for t in range(n):
        if boxes_A[t].overlaps(boxes_B[t], margin=0.0):
            discrete_events += 1

    # Analytical method (segment-based)
    result_ana = analytical_first_event(boxes_A, times, boxes_B, times)

    # Cases:
    #   discrete=0, analytical>0  → discrete missed events between waypoints (UNSAFE!)
    #   discrete>0, analytical=0  → shouldn't happen (analytical is superset)
    #   both 0                    → agree
    #   both >0                   → agree, analytical usually more granular
    return {
        "T": n,
        "discrete_events": discrete_events,
        "analytical_n_segments_with_event": result_ana["n_events"],
        "analytical_first_event_time": result_ana["first_event_time"],
        "n_intervals": len(result_ana["event_intervals"]),
        "discrete_says_no_event": (discrete_events == 0),
        "analytical_says_event":  (result_ana["n_events"] > 0),
        "discrete_unsafe": (discrete_events == 0 and result_ana["n_events"] > 0),
    }


if __name__ == "__main__":
    # Smoke test: E6 on the killer demo case that showed events=0 in discrete PoC
    csv = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs/t=15.0_RRTConnect_panda_three/shelf_0_wall_2.smoothed.csv"
    traj, T = load_trajectory(csv, num_arms=3)
    print(f"=== panda_three / shelf_0_wall_2 ({T} waypoints) ===\n")

    lp = {a: compute_link_positions_traj(traj[a], "panda_three", a) for a in range(3)}
    wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(3)}

    for pair in [(0, 1), (0, 2), (1, 2)]:
        a, b = pair
        cmp = compare_discrete_vs_analytical(wp_boxes[a], wp_boxes[b], traj["time"])
        marker = "  ⚠ UNSAFE" if cmp["discrete_unsafe"] else ""
        print(f"Pair ({a}, {b}):")
        print(f"  Discrete PoC:      {cmp['discrete_events']} waypoints with overlap")
        print(f"  Analytical:        {cmp['analytical_n_segments_with_event']} segments with overlap"
              f"   (first event at t={cmp['analytical_first_event_time']})")
        print(f"  Discrete unsafe?   {cmp['discrete_unsafe']}{marker}")
        print()
