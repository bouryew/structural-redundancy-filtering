"""
Parse APEX-MR adg.dot → activity schedule CSV (for async_tpg_analyzer.py)

用法:
  python parse_adg_to_csv.py <adg.dot 路徑> [輸出 CSV 路徑]

範例:
  python parse_adg_to_csv.py outputs/lego/cliff/adg.dot
  → 輸出 outputs/lego/cliff/adg_real.csv

Duration: 從 salient node timeStep 差 × dt_ms 算 (real)
Deps:     從 type-2 edges 抓 (real, cross-robot)

批次處理 11 個 task:
  for t in cliff bridge vessel faucet ...; do
    python parse_adg_to_csv.py outputs/lego/$t/adg.dot
  done
"""

import re
import sys
import os
from collections import defaultdict


DT_MS = 50  # APEX-MR 預設 waypoint 間隔 = 0.05s = 50ms (見 full_solution.csv)


def parse_adg_dot(dot_path):
    """Parse adg.dot → activities list"""
    with open(dot_path) as f:
        content = f.read()

    # Extract nodes: n{robot}_{step} [label="{type}{step}"]
    node_pat = re.compile(r'n(\d+)_(\d+)\s*\[label="([^"]+)"\]')
    nodes = {}  # (robot, step) -> label
    for m in node_pat.finditer(content):
        r, s = int(m.group(1)), int(m.group(2))
        lbl = m.group(3)
        nodes[(r, s)] = lbl

    # Extract edges: n{a}_{i} -> n{b}_{j}
    edge_pat = re.compile(r'n(\d+)_(\d+)\s*->\s*n(\d+)_(\d+)')
    type2_edges = []  # cross-robot only
    for m in edge_pat.finditer(content):
        ra, sa = int(m.group(1)), int(m.group(2))
        rb, sb = int(m.group(3)), int(m.group(4))
        if ra != rb:
            type2_edges.append(((ra, sa), (rb, sb)))

    # Group nodes by robot, sort by step
    per_robot = defaultdict(list)
    for (r, s), lbl in nodes.items():
        per_robot[r].append((s, lbl))
    for r in per_robot:
        per_robot[r].sort()

    # Build activities: consecutive salient nodes = 1 activity
    activities = []
    step_to_actid = {}  # (robot, end_step) → activity_id

    for r in sorted(per_robot.keys()):
        arm = chr(ord('A') + r)
        steps = per_robot[r]
        for i in range(1, len(steps)):
            prev_step, prev_lbl = steps[i-1]
            curr_step, curr_lbl = steps[i]
            duration_ms = (curr_step - prev_step) * DT_MS
            # activity_id = arm + label (label already includes step suffix, unique)
            act_id = f"{arm}_{curr_lbl}"
            activities.append({
                'arm': arm,
                'id': act_id,
                'duration_ms': duration_ms,
                'robot': r,
                'end_step': curr_step,
                'dep': '',
            })
            step_to_actid[(r, curr_step)] = act_id

    # Add type-2 deps: edge (ra,sa) -> (rb,sb)
    # means activity ending at (rb,sb) depends on activity ending at (ra,sa)
    dep_map = defaultdict(list)
    for (ra, sa), (rb, sb) in type2_edges:
        source = step_to_actid.get((ra, sa))
        target = step_to_actid.get((rb, sb))
        if source and target:
            dep_map[target].append(source)

    # Assign 1 dep per activity (analyzer supports single dep; if multiple, keep first)
    for act in activities:
        if act['id'] in dep_map:
            act['dep'] = dep_map[act['id']][0]

    return activities, dep_map


def write_csv(activities, output_path):
    with open(output_path, 'w') as f:
        f.write("arm_id,activity_id,duration_ms,dep_activity_id\n")
        for act in activities:
            f.write(f"{act['arm']},{act['id']},{act['duration_ms']:.0f},{act['dep']}\n")


def print_summary(activities, dep_map, dot_path):
    total_deps = sum(len(v) for v in dep_map.values())
    single_dep = sum(1 for v in dep_map.values() if len(v) == 1)
    multi_dep = sum(1 for v in dep_map.values() if len(v) > 1)
    total_duration = sum(a['duration_ms'] for a in activities)
    per_arm_dur = defaultdict(float)
    for a in activities:
        per_arm_dur[a['arm']] += a['duration_ms']

    print(f"\n=== {os.path.basename(os.path.dirname(dot_path))} ===")
    print(f"總 activity 數: {len(activities)}")
    print(f"Type-2 deps 總數: {total_deps} (single-dep act: {single_dep}, multi-dep act: {multi_dep})")
    print(f"每 arm busy time:")
    for arm, dur in sorted(per_arm_dur.items()):
        print(f"  Arm {arm}: {dur/1000:.2f} s")
    print(f"總 activity duration (sum): {total_duration/1000:.2f} s\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    dot_path = sys.argv[1]
    if not os.path.exists(dot_path):
        print(f"❌ 找不到 {dot_path}")
        sys.exit(1)

    csv_path = sys.argv[2] if len(sys.argv) > 2 else dot_path.replace('.dot', '_real.csv')

    activities, dep_map = parse_adg_dot(dot_path)
    write_csv(activities, csv_path)
    print_summary(activities, dep_map, dot_path)
    print(f"✅ CSV 已產生: {csv_path}")
    print(f"下一步: python async_tpg_analyzer.py {csv_path}")


if __name__ == '__main__':
    main()
