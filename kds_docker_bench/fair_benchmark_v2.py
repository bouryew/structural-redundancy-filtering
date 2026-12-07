#!/usr/bin/env python3
"""
Fair benchmark v2: runs VAMP-MR on 9 scenes AND extracts cc_time (narrow-phase only).
Assumes patched VAMP-MR that prints 'cc_time: X.XX ms (narrow-phase only)'.
"""
import csv, re, subprocess
from pathlib import Path

CBS_ROOT = Path("/root/catkin_ws/src/mr-shortcut/mr-shortcut/outputs/cbs")
VAMP_BIN = "mr_planner_core_plan"
OUT_ROOT = Path("/tmp/fair_bench_v2")
PLANNING_TIME = 5.0
SHORTCUT_TIME = 5.0

BENCH_TASKS = [
    (1, "panda_two",       "coop_down_coop_up",         2, 7),
    (2, "dual_gp4",        "left_forward_left_push",    2, 6),
    (3, "panda_three",     "ready_pose_wall1_pose",     3, 7),
    (4, "panda_three",     "wall1_pose_shelf_0",        3, 7),
    (5, "panda_four_bins", "up_four_bins_1",            4, 7),
    (6, "panda_four_bins", "four_bins_1_four_bins_2",   4, 7),
    (7, "panda_four_bins", "four_bins_2_three_bins_1",  4, 7),
    (8, "panda_four",      "ready_down",                4, 7),
    (9, "panda_four",      "down_front",                4, 7),
]


def extract_poses(csv_path, num_robots, dof):
    with csv_path.open() as f:
        rows = [r for r in csv.reader(f) if r and r[0] and not r[0].startswith("time")]
    if not rows:
        raise RuntimeError(f"No data in {csv_path}")
    first, last = rows[0], rows[-1]
    def fmt(vals):
        robots = []
        for r in range(num_robots):
            joints = vals[r*dof:(r+1)*dof]
            robots.append(",".join(f"{float(v):.6f}" for v in joints))
        return ";".join(robots)
    return fmt(first[1:1+num_robots*dof]), fmt(last[1:1+num_robots*dof])


def parse_output(out):
    r = {"tpg_ms": None, "col_checks": None, "cc_time_ms": None, "makespan_s": None,
         "type2_edges": None, "planner_time_s": None}
    m = re.search(r"TPG initialized with (\d+) nodes and (\d+) type 2 edges, makespan ([\d.]+) s", out)
    if m:
        r["type2_edges"] = int(m.group(2)); r["makespan_s"] = float(m.group(3))
    m = re.search(r"in ([\d.]+) s, (\d+) col checks", out)
    if m:
        r["tpg_ms"] = float(m.group(1)) * 1000.0
        r["col_checks"] = int(m.group(2))
    m = re.search(r"cc_time: ([\d.]+) ms", out)
    if m:
        r["cc_time_ms"] = float(m.group(1))
    m = re.search(r"planner_time=([\d.]+)s", out)
    if m:
        r["planner_time_s"] = float(m.group(1))
    return r


def run_task(scene_id, env, task_csv, num_robots, dof):
    csv_path = CBS_ROOT / env / f"{task_csv}.csv"
    if not csv_path.exists():
        return None, "MISSING"
    start, goal = extract_poses(csv_path, num_robots, dof)
    out_dir = OUT_ROOT / env / task_csv
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [VAMP_BIN,
           "--vamp-environment", env,
           "--num-robots", str(num_robots),
           "--planner", "composite_rrt",
           "--planning-time", str(PLANNING_TIME),
           "--shortcut-time", str(SHORTCUT_TIME),
           "--start", start, "--goal", goal,
           "--output-dir", str(out_dir)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        raw = proc.stdout + proc.stderr
        # Save raw output for debugging
        (out_dir / "raw.log").write_text(raw)
        return parse_output(raw), raw
    except subprocess.TimeoutExpired:
        return None, "TIMEOUT"


if __name__ == "__main__":
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    results = []

    for sid, env, task, N, dof in BENCH_TASKS:
        print(f"\n[Scene {sid}] {env} / {task}")
        r, raw = run_task(sid, env, task, N, dof)
        if r is None:
            print(f"   ❌ {raw}")
            continue
        if r["tpg_ms"] is None:
            print(f"   ⚠️ Could not parse (VAMP may have failed)")
            print(f"      Last lines: {raw[-300:] if raw else '(no output)'}")
            results.append({"scene": sid, "env": env, "task": task, "status": "FAIL"})
            continue
        print(f"   ✓ TPG_total={r['tpg_ms']:.2f} ms  |  cc_time={r['cc_time_ms']:.2f} ms "
              f"|  col_checks={r['col_checks']}  |  edges={r['type2_edges']}  "
              f"|  makespan={r['makespan_s']} s")
        results.append({"scene": sid, "env": env, "task": task,
                        "tpg_ms": r["tpg_ms"], "cc_time_ms": r["cc_time_ms"],
                        "col_checks": r["col_checks"], "type2_edges": r["type2_edges"],
                        "makespan_s": r["makespan_s"], "status": "OK"})

    # Summary
    print("\n" + "="*100)
    print("FAIR BENCHMARK v2 — VAMP-MR narrow-phase (cc_time) on YOUR hardware")
    print("="*100)
    print(f"{'#':>2} {'Env':<18} {'Task':<32} {'TPG(ms)':>10} {'cc_time(ms)':>13} {'col_ck':>8}")
    print("-"*100)
    for r in results:
        if r.get("status") != "OK":
            print(f"{r['scene']:>2} {r['env']:<18} {r['task']:<32} FAIL")
        else:
            print(f"{r['scene']:>2} {r['env']:<18} {r['task']:<32} "
                  f"{r['tpg_ms']:>10.2f} {r['cc_time_ms']:>13.2f} {r['col_checks']:>8}")

    # CSV
    csv_out = OUT_ROOT / "summary_v2.csv"
    with csv_out.open("w") as f:
        w = csv.DictWriter(f, fieldnames=["scene","env","task","tpg_ms","cc_time_ms",
                                          "col_checks","type2_edges","makespan_s","status"])
        w.writeheader()
        for r in results:
            w.writerow({k: r.get(k, "") for k in w.fieldnames})
    print(f"\nSaved: {csv_out}")
