"""
Event-driven (KDS-style) overlap detection between two arm trajectories.

Compares:
    M1. Static AABB (Week 1):    1 box per traj, 1 overlap check per pair
    M2. Time-slice (Naive CD):    check every waypoint pair (T_A × T_B)
    M3. Kinetic per-waypoint:    walk through time, count "events"
                                   where AABB_A(t_i) ∩ AABB_B(t_j) ≠ ∅
    M4. Per-link kinetic:         M3 but with per-link AABB (49 link-pairs)

For 7/10 PoC, we count operations + show events << timesteps in
spatially-distributed cases.
"""

import numpy as np
from aabb import AABB, static_aabb, per_waypoint_aabb, per_link_per_waypoint_aabb


# ---------------------------------------------------------------------
# M1: Static AABB (Week 1 baseline)
# ---------------------------------------------------------------------
def static_filter(boxes_A, boxes_B, margin=0.05):
    """Static AABB filter on entire trajectory pair.
    boxes_A, boxes_B: single AABB each.
    Returns dict with #ops + filter result."""
    overlap = boxes_A.overlaps(boxes_B, margin=margin)
    return {
        "method": "static_aabb",
        "n_ops": 1,
        "pruned": (not overlap),
    }


# ---------------------------------------------------------------------
# M2: Time-slice (Naive CD)
# ---------------------------------------------------------------------
def time_slice_cd(boxes_per_waypoint_A, boxes_per_waypoint_B, margin=0.0):
    """Pretend CD at every waypoint pair. Count operations + events.
    Returns dict with n_ops (= T_A × T_B), n_events (= overlapping pairs)."""
    T_A = len(boxes_per_waypoint_A)
    T_B = len(boxes_per_waypoint_B)
    n_events = 0
    for i in range(T_A):
        for j in range(T_B):
            if boxes_per_waypoint_A[i].overlaps(boxes_per_waypoint_B[j], margin):
                n_events += 1
    return {
        "method": "time_slice",
        "n_ops": T_A * T_B,
        "n_events": n_events,
        "T_A": T_A,
        "T_B": T_B,
    }


# ---------------------------------------------------------------------
# M3: Kinetic per-waypoint (event-driven walk)
# ---------------------------------------------------------------------
def kinetic_walk(boxes_per_waypoint_A, times_A,
                 boxes_per_waypoint_B, times_B,
                 margin=0.0):
    """
    KDS-style walk through time. Maintains "current event certificate":
        at every (i, j) state, advance whichever has smaller next-time.
    Counts ops (overlap-checks performed) and events (overlap fired).

    This approximates O(T_A + T_B + events) instead of O(T_A × T_B).
    """
    T_A = len(boxes_per_waypoint_A)
    T_B = len(boxes_per_waypoint_B)
    n_ops = 0
    n_events = 0
    event_times = []  # list of t where overlap fires
    i, j = 0, 0
    while i < T_A and j < T_B:
        n_ops += 1
        if boxes_per_waypoint_A[i].overlaps(boxes_per_waypoint_B[j], margin):
            n_events += 1
            event_times.append((times_A[i] + times_B[j]) / 2.0)
        # Advance the trajectory with smaller next time
        next_t_A = times_A[i+1] if i+1 < T_A else np.inf
        next_t_B = times_B[j+1] if j+1 < T_B else np.inf
        if next_t_A <= next_t_B:
            i += 1
        else:
            j += 1
    return {
        "method": "kinetic_walk",
        "n_ops": n_ops,
        "n_events": n_events,
        "event_times": event_times,
        "T_A": T_A,
        "T_B": T_B,
    }


# ---------------------------------------------------------------------
# M4: Per-link kinetic (deeper filter)
# ---------------------------------------------------------------------
def per_link_kinetic_walk(per_link_A, times_A, per_link_B, times_B,
                          margin=0.0, n_links=9):
    """
    Like kinetic_walk but check segment-pair AABBs at each (i,j) step.
    Updated to auto-detect number of segments from per_link_A[0] length
    (8 for segment-based cascade; was 9 for the old point-based).
    Reports: ops (= n_segs^2 per step), events (#segment-pair overlaps),
    and "any-overlap events" (#waypoint pairs where >=1 segment-pair overlapped).
    """
    T_A = len(per_link_A)
    T_B = len(per_link_B)
    # Auto-detect: segment-based returns 8 per waypoint, point-based returns 9.
    n_segs_A = len(per_link_A[0]) if T_A > 0 else n_links
    n_segs_B = len(per_link_B[0]) if T_B > 0 else n_links
    n_ops = 0
    n_link_events = 0
    n_any_overlap_events = 0
    event_times = []
    i, j = 0, 0
    while i < T_A and j < T_B:
        any_overlap = False
        for la in range(n_segs_A):
            for lb in range(n_segs_B):
                n_ops += 1
                if per_link_A[i][la].overlaps(per_link_B[j][lb], margin):
                    n_link_events += 1
                    any_overlap = True
        if any_overlap:
            n_any_overlap_events += 1
            event_times.append((times_A[i] + times_B[j]) / 2.0)
        # Advance
        next_t_A = times_A[i+1] if i+1 < T_A else np.inf
        next_t_B = times_B[j+1] if j+1 < T_B else np.inf
        if next_t_A <= next_t_B:
            i += 1
        else:
            j += 1
    return {
        "method": "per_link_kinetic",
        "n_ops": n_ops,
        "n_link_events": n_link_events,
        "n_any_overlap_events": n_any_overlap_events,
        "event_times": event_times,
        "T_A": T_A,
        "T_B": T_B,
    }


if __name__ == "__main__":
    # Smoke test on panda_three pair (0,1)
    from aabb import load_trajectory, compute_link_positions_traj, per_waypoint_aabb, static_aabb, per_link_per_waypoint_aabb

    csv = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs/t=15.0_RRTConnect_panda_three/shelf_0_wall1_pose.smoothed.csv"
    traj, T = load_trajectory(csv, num_arms=3)

    print(f"=== panda_three / shelf_0_wall1_pose ({T} waypoints, dur {traj['time'][-1]:.1f}s) ===\n")

    # Compute link positions for all 3 arms
    lp = {a: compute_link_positions_traj(traj[a], "panda_three", a) for a in range(3)}

    # Static AABBs
    static_boxes = {a: static_aabb(lp[a]) for a in range(3)}
    wp_boxes = {a: per_waypoint_aabb(lp[a]) for a in range(3)}

    for pair in [(0, 1), (0, 2), (1, 2)]:
        a, b = pair
        print(f"--- Pair ({a}, {b}) ---")
        r1 = static_filter(static_boxes[a], static_boxes[b])
        r2 = time_slice_cd(wp_boxes[a], wp_boxes[b])
        r3 = kinetic_walk(wp_boxes[a], traj["time"],
                         wp_boxes[b], traj["time"])
        print(f"  M1 Static:       pruned={r1['pruned']}  (1 op)")
        print(f"  M2 Time-slice:   {r2['n_ops']} ops, {r2['n_events']} events")
        print(f"  M3 Kinetic walk: {r3['n_ops']} ops, {r3['n_events']} events"
              f"   → speedup vs M2 ops: {r2['n_ops']/r3['n_ops']:.1f}×")
        print()
