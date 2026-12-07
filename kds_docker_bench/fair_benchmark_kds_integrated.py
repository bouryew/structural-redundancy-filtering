#!/usr/bin/env python3
"""
Run KDS-integrated VAMP-MR benchmark.
Sets KDS_ENABLED=1 + VAMP_KDS_ENV=<env> per scene.
"""
import csv, os, re, subprocess
from pathlib import Path

CBS_ROOT = Path("/root/catkin_ws/src/mr-shortcut/mr-shortcut/outputs/cbs")
VAMP_BIN = "mr_planner_core_plan"
OUT_ROOT = Path("/tmp/fair_bench_kds_integrated")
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
    r = {"tpg_ms": None, "col_checks": None, "cc_time_ms": None,
         "kds_precompute_ms": None, "makespan_s": None, "type2_edges": None}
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
    m = re.search(r"KDS precomputed in ([\d.]+) ms", out)
    if m:
        r["kds_precompute_ms"] = float(m.group(1))
    return r


def run_task(scene_id, env, task_csv, num_robots, dof, kds_enabled=False):
    csv_path = CBS_ROOT / env / f"{task_csv}.csv"
    if not csv_path.exists():
        return None
    start, goal = extract_poses(csv_path, num_robots, dof)
    mode_tag = "kds" if kds_enabled else "vamp"
    out_dir = OUT_ROOT / mode_tag / env / task_csv
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [VAMP_BIN,
           "--vamp-environment", env,
           "--num-robots", str(num_robots),
           "--planner", "composite_rrt",
           "--planning-time", str(PLANNING_TIME),
           "--shortcut-time", str(SHORTCUT_TIME),
           "--start", start, "--goal", goal,
           "--output-dir", str(out_dir)]
    env_vars = os.environ.copy()
    if kds_enabled:
        env_vars["KDS_ENABLED"] = "1"
        env_vars["VAMP_KDS_ENV"] = env
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180, env=env_vars)
        raw = proc.stdout + proc.stderr
        (out_dir / "raw.log").write_text(raw)
        return parse_output(raw)
    except subprocess.TimeoutExpired:
        return None


if __name__ == "__main__":
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    print("=" * 100)
    print("KDS-integrated fair benchmark: run each scene TWICE (VAMP baseline vs KDS integrated)")
    print("=" * 100)

    results = []
    for sid, env, task, N, dof in BENCH_TASKS:
        print(f"\n[Scene {sid}] {env} / {task}")

        # Run 1: VAMP baseline (no KDS)
        print(f"  → VAMP baseline...", end=" ", flush=True)
        r_vamp = run_task(sid, env, task, N, dof, kds_enabled=False)
        if r_vamp is None or r_vamp["tpg_ms"] is None:
            print("FAIL"); vamp_ms = None
        else:
            vamp_ms = r_vamp["tpg_ms"]
            print(f"TPG={vamp_ms:.2f} ms")

        # Run 2: KDS integrated
        print(f"  → KDS integrated...", end=" ", flush=True)
        r_kds = run_task(sid, env, task, N, dof, kds_enabled=True)
        if r_kds is None or r_kds["tpg_ms"] is None:
            print("FAIL"); kds_ms = None; kds_precompute = None
        else:
            kds_ms = r_kds["tpg_ms"]
            kds_precompute = r_kds["kds_precompute_ms"]
            print(f"TPG={kds_ms:.2f} ms (precompute={kds_precompute:.2f} ms)")

        speedup = (vamp_ms / kds_ms) if (vamp_ms and kds_ms) else None
        results.append({
            "scene": sid, "env": env, "task": task,
            "vamp_ms": vamp_ms, "kds_ms": kds_ms,
            "kds_precompute_ms": kds_precompute,
            "speedup": speedup,
        })

    print()
    print("=" * 100)
    print("FINAL KDS-INTEGRATED FAIR BENCHMARK")
    print("=" * 100)
    print(f"{'#':>2} {'Env':<18} {'Task':<26} {'VAMP(ms)':>10} {'KDS(ms)':>10} {'Precompute':>12} {'Speedup':>10}")
    print("-" * 100)
    total_vamp = 0; total_kds = 0
    for r in results:
        vs = "FAIL" if r['vamp_ms'] is None else f"{r['vamp_ms']:>10.2f}"
        ks = "FAIL" if r['kds_ms']  is None else f"{r['kds_ms']:>10.2f}"
        pc = "-"    if r['kds_precompute_ms'] is None else f"{r['kds_precompute_ms']:>12.2f}"
        sp = "-"    if r['speedup'] is None else f"{r['speedup']:>10.2f}×"
        print(f"{r['scene']:>2} {r['env']:<18} {r['task']:<26} {vs} {ks} {pc} {sp}")
        if r['vamp_ms'] and r['kds_ms']:
            total_vamp += r['vamp_ms']
            total_kds  += r['kds_ms']

    if total_vamp > 0 and total_kds > 0:
        print("-" * 100)
        print(f"  Overall: VAMP {total_vamp:.1f} ms → KDS {total_kds:.1f} ms  →  {total_vamp/total_kds:.2f}× speedup")

    csv_out = OUT_ROOT / "summary.csv"
    with csv_out.open("w") as f:
        w = csv.DictWriter(f, fieldnames=["scene","env","task","vamp_ms","kds_ms","kds_precompute_ms","speedup"])
        w.writeheader()
        for r in results:
            w.writerow(r)
    print(f"\nSaved: {csv_out}")
