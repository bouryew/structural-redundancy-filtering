"""
AABB (Axis-Aligned Bounding Box) computation for multi-arm trajectories.

Includes:
    - StaticAABB: one box per entire trajectory (Week 1 baseline)
    - WaypointAABB: one box per waypoint (Kinetic discrete-time prototype)
    - PerLinkAABB: per-link boxes at each waypoint (Per-link upgrade)

The Kinetic AABB(t) "event time" finder lives in event_kds.py.
"""

import numpy as np
import pandas as pd
from panda_fk import panda_link_positions, ROBOT_BASES


class AABB:
    __slots__ = ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax")

    def __init__(self, xmin=np.inf, xmax=-np.inf,
                 ymin=np.inf, ymax=-np.inf,
                 zmin=np.inf, zmax=-np.inf):
        self.xmin, self.xmax = xmin, xmax
        self.ymin, self.ymax = ymin, ymax
        self.zmin, self.zmax = zmin, zmax

    def expand(self, points):
        """points: (N, 3) array"""
        if len(points) == 0:
            return
        pts = np.asarray(points)
        self.xmin = min(self.xmin, pts[:, 0].min())
        self.xmax = max(self.xmax, pts[:, 0].max())
        self.ymin = min(self.ymin, pts[:, 1].min())
        self.ymax = max(self.ymax, pts[:, 1].max())
        self.zmin = min(self.zmin, pts[:, 2].min())
        self.zmax = max(self.zmax, pts[:, 2].max())

    def overlaps(self, o, margin=0.0):
        if self.xmax + margin < o.xmin or self.xmin - margin > o.xmax:
            return False
        if self.ymax + margin < o.ymin or self.ymin - margin > o.ymax:
            return False
        if self.zmax + margin < o.zmin or self.zmin - margin > o.zmax:
            return False
        return True

    def __repr__(self):
        return (f"AABB(x=[{self.xmin:+.2f},{self.xmax:+.2f}] "
                f"y=[{self.ymin:+.2f},{self.ymax:+.2f}] "
                f"z=[{self.zmin:+.2f},{self.zmax:+.2f}])")


def load_trajectory(csv_path, num_arms):
    """
    Load smoothed trajectory CSV from mr-shortcut output.
    Returns dict: {arm_idx: (T, 7) joint array, "time": (T,) seconds}
    """
    df = pd.read_csv(csv_path)
    T = len(df)
    result = {"time": df["time"].values}
    for a in range(num_arms):
        cols = [f"q{a}_{j}" for j in range(7)]
        result[a] = df[cols].values  # (T, 7)
    return result, T


def compute_link_positions_traj(traj_q, env_name, arm_idx):
    """
    For arm `arm_idx` with trajectory `traj_q` (T, 7), compute (T, 9, 3) link positions.
    """
    base = ROBOT_BASES[env_name][arm_idx]
    T = len(traj_q)
    out = np.zeros((T, 9, 3))
    for t in range(T):
        out[t] = panda_link_positions(traj_q[t], base["xyz"], base["rpy"])
    return out


def static_aabb(link_positions_traj):
    """Week 1 baseline: 1 AABB enclosing entire trajectory.
    Input: (T, L, 3) array. Returns AABB."""
    box = AABB()
    flat = link_positions_traj.reshape(-1, 3)
    box.expand(flat)
    return box


def per_waypoint_aabb(link_positions_traj):
    """Kinetic discrete: 1 AABB per waypoint.
    Input: (T, L, 3). Returns list of T AABBs."""
    T = len(link_positions_traj)
    boxes = []
    for t in range(T):
        b = AABB()
        b.expand(link_positions_traj[t])
        boxes.append(b)
    return boxes


def per_link_per_waypoint_aabb(link_positions_traj, link_radius=0.08):
    """Per-link upgrade: at each waypoint, each link gets its own AABB
    (point inflated by link_radius to approximate link mesh extent).
    Input: (T, L, 3). Returns (T, L) list-of-lists of AABBs."""
    T, L, _ = link_positions_traj.shape
    out = []
    for t in range(T):
        row = []
        for l in range(L):
            p = link_positions_traj[t, l]
            b = AABB(
                xmin=p[0]-link_radius, xmax=p[0]+link_radius,
                ymin=p[1]-link_radius, ymax=p[1]+link_radius,
                zmin=p[2]-link_radius, zmax=p[2]+link_radius,
            )
            row.append(b)
        out.append(row)
    return out


if __name__ == "__main__":
    # Smoke test
    import sys
    csv = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs/t=15.0_RRTConnect_panda_three/shelf_0_wall1_pose.smoothed.csv"
    traj, T = load_trajectory(csv, num_arms=3)
    print(f"Loaded trajectory: {T} waypoints, time range [{traj['time'][0]:.2f}, {traj['time'][-1]:.2f}]s")
    for arm in range(3):
        lp = compute_link_positions_traj(traj[arm], "panda_three", arm)
        box = static_aabb(lp)
        print(f"  Arm {arm} static AABB: {box}")
