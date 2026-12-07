#!/usr/bin/env python3
"""
Fair benchmark: run VAMP-MR on the same start/goal poses as mr-shortcut CBS.

Reads mr-shortcut CBS csv files (first row = start, last row = goal),
extracts joint values, formats for VAMP-MR --start --goal,
runs mr_planner_core_plan, captures TPG time and col_checks.

Usage:
   python3 fair_benchmark_vamp_mr.py

Run inside Docker after VAMP-MR is installed (binary in /usr/local/bin/).
"""

import csv
import re
import subprocess
import sys
from pathlib import Path

# === 設定 ===
CBS_ROOT = Path("/root/catkin_ws/src/mr-shortcut/mr-shortcut/outputs/cbs")
VAMP_BIN = "mr_planner_core_plan"
OUT_ROOT = Path("/tmp/fair_bench")
PLANNING_TIME = 5.0
SHORTCUT_TIME = 5.0

# 對應到 mr-shortcut 的 9 個 scene benchmark (跟 6/22 AABB Week 1 一致)
# 格式: (scene_name, num_robots, [(task_csv_name, ...)])
BENCH_TASKS = [
    ("panda_two", 2, [
        "coop_down_coop_up.csv",       # Scene 1: panda_two typical
    ]),
    ("dual_gp4", 2, [
        "left_forward_left_push.csv",  # Scene 2: dual_gp4 only (single typical)
    ]),
    ("panda_three", 3, [
        "ready_pose_wall1_pose.csv",   # Scene 3: panda_three T1 (up→wall1, 6/22 setup)
        "wall1_pose_shelf_0.csv",      # Scene 4: panda_three T2 (wall1→shelf, hard case)
    ]),
    ("panda_four_bins", 4, [
        "up_four_bins_1.csv",          # Scene 5: panda_four_bins T1 (up→4b_1, AABB 50%)
        "four_bins_1_four_bins_2.csv", # Scene 6: panda_four_bins T2 (4b_1→4b_2, AABB 67%)
        "four_bins_2_three_bins_1.csv",# Scene 7: panda_four_bins T3 (4b_2→3b_1, AABB 100%)
    ]),
    ("panda_four", 4, [
        "ready_down.csv",              # Scene 8: panda_four T1 (ready→down, AABB 100%)
        "down_front.csv",              # Scene 9: panda_four T2 (down→front, AABB 17% overhead)
    ]),
]


def extract_poses(csv_path: Path, num_robots: int, dof: int = 7):
    """Read first/last data rows, return (start_str, goal_str) for VAMP-MR."""
    with csv_path.open() as f:
        reader = csv.reader(f)
        rows = list(reader)
    # Skip header (first row starts with 'time_from_start' or similar)
    data_rows = [r for r in rows if r and r[0] and not r[0].startswith("time")]
    if not data_rows:
        raise RuntimeError(f"No data rows in {csv_path}")

    first = data_rows[0]
    last = data_rows[-1]
    # Skip the time column (first), then take 28 joint values
    expected = num_robots * dof
    first_joints = [float(x) for x in first[1:1 + expected]]
    last_joints = [float(x) for x in last[1:1 + expected]]

    def fmt(vals):
        robots = []
        for r in range(num_robots):
            joints = vals[r * dof:(r + 1) * dof]
            robots.append(",".join(f"{v:.6f}" for v in joints))
        return ";".join(robots)

    return fmt(first_joints), fmt(last_joints)


def run_vamp_mr(scene: str, num_robots: int, start: str, goal: str, out_dir: Path):
    """Run VAMP-MR with given start/goal, parse output."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        VAMP_BIN,
        "--vamp-environment", scene,
        "--num-robots", str(num_robots),
        "--planner", "composite_rrt",
        "--planning-time", str(PLANNING_TIME),
        "--shortcut-time", str(SHORTCUT_TIME),
        "--start", start,
        "--goal", goal,
        "--output-dir", str(out_dir),
    ]
    print(f"  Running: {' '.join(cmd[:4])} ... (start/goal omitted)")
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return parse_output(proc.stdout + proc.stderr), proc.stdout + proc.stderr


def parse_output(out: str):
    """Extract TPG time, col_checks, makespan from VAMP-MR stdout."""
    result = {"tpg_time_s": None, "col_checks": None, "makespan_s": None,
              "type2_edges": None, "nodes": None, "planner_time_s": None,
              "shortcut_makespan_s": None}

    # TPG init: "TPG initialized with X nodes and Y type 2 edges, makespan Z s"
    m = re.search(r"TPG initialized with (\d+) nodes and (\d+) type 2 edges, makespan ([\d.]+) s",
                  out)
    if m:
        result["nodes"] = int(m.group(1))
        result["type2_edges"] = int(m.group(2))
        result["makespan_s"] = float(m.group(3))

    # "in W.WWW s, V col checks"
    m = re.search(r"in ([\d.]+) s, (\d+) col checks", out)
    if m:
        result["tpg_time_s"] = float(m.group(1))
        result["col_checks"] = int(m.group(2))

    # "Planning completed successfully (planner_time=X.XXXs)"
    m = re.search(r"planner_time=([\d.]+)s", out)
    if m:
        result["planner_time_s"] = float(m.group(1))

    # "Shortcutting done, new makespan X.XXX"
    m = re.search(r"Shortcutting done, new makespan ([\d.]+)", out)
    if m:
        result["shortcut_makespan_s"] = float(m.group(1))

    return result


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    results = []
    for scene, num_robots, csvs in BENCH_TASKS:
        print(f"\n========== {scene} (N={num_robots}) ==========")
        for csv_name in csvs:
            csv_path = CBS_ROOT / scene / csv_name
            if not csv_path.exists():
                print(f"  ⚠️ Missing: {csv_path}")
                continue
            try:
                start, goal = extract_poses(csv_path, num_robots)
            except Exception as e:
                print(f"  ❌ Extract failed: {e}")
                continue

            task = csv_name.replace(".csv", "")
            out_dir = OUT_ROOT / scene / task
            print(f"\n  -- Task: {task}")
            try:
                stats, raw = run_vamp_mr(scene, num_robots, start, goal, out_dir)
            except subprocess.TimeoutExpired:
                print(f"  ❌ Timeout")
                continue
            except Exception as e:
                print(f"  ❌ Run failed: {e}")
                continue

            if stats["tpg_time_s"] is None:
                print(f"  ⚠️ Could not parse TPG output. Last 10 lines:")
                for line in raw.splitlines()[-10:]:
                    print(f"    {line}")
                continue

            print(f"  ✓ TPG: {stats['tpg_time_s']*1000:.2f} ms | "
                  f"col_checks: {stats['col_checks']} | "
                  f"edges: {stats['type2_edges']} | "
                  f"makespan: {stats['makespan_s']} s | "
                  f"post-shortcut: {stats['shortcut_makespan_s']} s")
            results.append({"scene": scene, "task": task, **stats})

    # Print summary table
    print("\n" + "=" * 80)
    print("VAMP-MR Fair Benchmark Results (same start/goal as mr-shortcut CBS)")
    print("=" * 80)
    print(f"{'Scene':<20} {'Task':<35} {'TPG (ms)':>10} {'col_chk':>8} {'edges':>6} {'mksp':>6}")
    for r in results:
        print(f"{r['scene']:<20} {r['task']:<35} "
              f"{r['tpg_time_s']*1000:>10.2f} {r['col_checks']:>8} "
              f"{r['type2_edges']:>6} {r['makespan_s']:>6.2f}")

    # Write CSV summary
    out_csv = OUT_ROOT / "summary.csv"
    with out_csv.open("w") as f:
        writer = csv.DictWriter(f, fieldnames=["scene", "task", "tpg_time_s",
                                                "col_checks", "type2_edges",
                                                "makespan_s", "shortcut_makespan_s",
                                                "planner_time_s", "nodes"])
        writer.writeheader()
        writer.writerows(results)
    print(f"\n✓ Summary written to {out_csv}")


if __name__ == "__main__":
    main()
