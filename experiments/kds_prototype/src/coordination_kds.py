"""
E25: Coordination-Aware KDS PoC (F 方向 hack demo).

思路:
    傳統 KDS:  「兩臂會不會撞?」 → 只答 yes/no
    Coordination-Aware KDS:  「兩臂該誰先動?」
        Event 增加型別:
            • enter-critical-zone: 一臂進入共享區域
            • exit-critical-zone: 一臂離開共享區域
        Certificate 換掉:
            傳統: 「兩 AABB 不重疊」
            新版: 「當前 leader/follower 分配保持 optimal 直到 t*」

實驗:
    對 158 pair (5 環境) 中 GT 碰撞的 pair, 分析 coordination mode:
        Mode S (Sequential): A 完全離開共享區前 B 沒進來 → 明確 leader
        Mode O (Overlap):    兩臂共享區時間重疊 → 必須加 edge
        Mode I (Independent): 共享區從沒有兩臂同時 (碰撞是 near-miss)

    對 Mode O 的 pair:
        比較兩種 edge direction 選擇:
            (a) 傳統 mr-shortcut: 按 task ID 順序決定 i→j
            (b) Coordination-KDS: 按「哪個方向 wait 時間短」決定
        Metric: 累積 wait time 減少多少
"""

import os, glob
import numpy as np
import pandas as pd
from aabb import AABB, load_trajectory, compute_link_positions_traj
from soundness_check import ground_truth_pair_collides
from soundness_check_v2 import inflated_static_aabb

ENVS = {
    "panda_two":       (2, "t=15.0_RRTConnect_panda_two"),
    "panda_three":     (3, "t=15.0_RRTConnect_panda_three"),
    "panda_four":      (4, "t=15.0_RRTConnect_panda_four"),
    "panda_four_bins": (4, "t=15.0_RRTConnect_panda_four_bins"),
    "panda_two_rod":   (2, "t=15.0_RRTConnect_panda_two_rod"),
}
BASE_DIR = "/sessions/ecstatic-trusting-meitner/mnt/mr-shortcut/mr-shortcut/outputs/tpgs"
R = 0.08  # Panda capsule 8cm


def critical_zone(aabb_A, aabb_B, margin=0.0):
    """共享區 = 兩 static AABB 的 intersection (若不 overlap 則 None)"""
    xmin = max(aabb_A.xmin, aabb_B.xmin) - margin
    xmax = min(aabb_A.xmax, aabb_B.xmax) + margin
    ymin = max(aabb_A.ymin, aabb_B.ymin) - margin
    ymax = min(aabb_A.ymax, aabb_B.ymax) + margin
    zmin = max(aabb_A.zmin, aabb_B.zmin) - margin
    zmax = min(aabb_A.zmax, aabb_B.zmax) + margin
    if xmin > xmax or ymin > ymax or zmin > zmax:
        return None
    z = AABB(xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax, zmin=zmin, zmax=zmax)
    return z


def link_pos_in_zone(link_positions, zone):
    """link_positions: (T, 9, 3). 回傳 (T,) bool: 該時刻是否有任何 link 在 zone 內"""
    # For each time step, check if any link position is inside the AABB zone
    x = link_positions[:, :, 0]  # (T, 9)
    y = link_positions[:, :, 1]
    z = link_positions[:, :, 2]
    in_x = (x >= zone.xmin) & (x <= zone.xmax)
    in_y = (y >= zone.ymin) & (y <= zone.ymax)
    in_z = (z >= zone.zmin) & (z <= zone.zmax)
    in_zone = in_x & in_y & in_z  # (T, 9)
    return in_zone.any(axis=1)  # (T,)


def analyze_coordination(lp_A, lp_B, times, zone):
    """
    回傳 coordination analysis:
        occupancy_A: [t_enter, t_exit] intervals when A is in zone
        occupancy_B: same for B
        mode: 'S' (sequential), 'O' (overlap), 'I' (independent)
        leader: 'A', 'B', or None
        wait_if_A_leads: B 等 A 的 wait time
        wait_if_B_leads: A 等 B 的 wait time
    """
    in_A = link_pos_in_zone(lp_A, zone)
    in_B = link_pos_in_zone(lp_B, zone)

    # Simple: single interval per arm (first-in to last-in)
    if not in_A.any() and not in_B.any():
        return dict(mode='I', leader=None, wait_A_leads=0, wait_B_leads=0,
                    t_A_in=None, t_A_out=None, t_B_in=None, t_B_out=None)

    def first_last(mask):
        idx = np.where(mask)[0]
        if len(idx) == 0:
            return None, None
        return times[idx[0]], times[idx[-1]]

    t_A_in, t_A_out = first_last(in_A)
    t_B_in, t_B_out = first_last(in_B)

    # Independent: only one arm ever in zone
    if t_A_in is None or t_B_in is None:
        return dict(mode='I', leader=('A' if t_B_in is None else 'B'),
                    wait_A_leads=0, wait_B_leads=0,
                    t_A_in=t_A_in, t_A_out=t_A_out, t_B_in=t_B_in, t_B_out=t_B_out)

    # Check overlap of zone-occupancy intervals
    if t_A_out < t_B_in:
        # A leaves before B enters → Sequential, A leads naturally
        return dict(mode='S', leader='A',
                    wait_A_leads=0,  # already ordered
                    wait_B_leads=t_B_out - t_A_in,  # if force B to lead, A waits full B duration
                    t_A_in=t_A_in, t_A_out=t_A_out, t_B_in=t_B_in, t_B_out=t_B_out)
    if t_B_out < t_A_in:
        # B leaves before A enters → Sequential, B leads
        return dict(mode='S', leader='B',
                    wait_A_leads=t_A_out - t_B_in,
                    wait_B_leads=0,
                    t_A_in=t_A_in, t_A_out=t_A_out, t_B_in=t_B_in, t_B_out=t_B_out)

    # Overlap: both in zone simultaneously
    # If A leads (A→B edge): B must wait until A exits critical zone → wait_time = t_A_out - t_B_in
    # If B leads: A waits t_B_out - t_A_in
    wait_A_leads = max(0.0, t_A_out - t_B_in)
    wait_B_leads = max(0.0, t_B_out - t_A_in)
    return dict(mode='O',
                leader='A' if wait_A_leads < wait_B_leads else 'B',
                wait_A_leads=wait_A_leads,
                wait_B_leads=wait_B_leads,
                t_A_in=t_A_in, t_A_out=t_A_out, t_B_in=t_B_in, t_B_out=t_B_out)


if __name__ == "__main__":
    print("=" * 80)
    print("E25: Coordination-Aware KDS PoC")
    print("=" * 80)

    rows = []
    for env_name, (num_arms, dir_name) in ENVS.items():
        csvs = sorted(glob.glob(os.path.join(BASE_DIR, dir_name, "*.smoothed.csv")))
        for csv in csvs:
            task = os.path.basename(csv).replace(".smoothed.csv", "")
            try:
                traj, T = load_trajectory(csv, num_arms)
            except Exception:
                continue
            if T < 5:
                continue

            lp = {}
            for a in range(num_arms):
                lp[a] = compute_link_positions_traj(traj[a], env_name, a)

            for a in range(num_arms):
                for b in range(a+1, num_arms):
                    aabb_A = inflated_static_aabb(lp[a], R)
                    aabb_B = inflated_static_aabb(lp[b], R)
                    zone = critical_zone(aabb_A, aabb_B)
                    if zone is None:
                        continue  # Tier 1 prune, no coordination needed

                    gt = ground_truth_pair_collides(lp[a], lp[b], r=R)
                    coord = analyze_coordination(lp[a], lp[b], traj["time"], zone)

                    # Naive baseline: TPG picks direction by task ID (always A→B)
                    naive_direction = 'A'
                    naive_wait = coord['wait_A_leads']

                    # Coordination-KDS: picks direction by min wait
                    kds_direction = coord['leader']
                    kds_wait = min(coord['wait_A_leads'], coord['wait_B_leads'])
                    if coord['leader'] is None:
                        kds_wait = 0.0

                    rows.append({
                        'env': env_name, 'task': task, 'pair': f'{a}-{b}',
                        'gt_collision': gt,
                        'mode': coord['mode'],
                        't_A_in':  coord['t_A_in'],  't_A_out': coord['t_A_out'],
                        't_B_in':  coord['t_B_in'],  't_B_out': coord['t_B_out'],
                        'wait_A_leads': coord['wait_A_leads'],
                        'wait_B_leads': coord['wait_B_leads'],
                        'naive_dir': naive_direction, 'naive_wait': naive_wait,
                        'kds_dir': kds_direction,     'kds_wait': kds_wait,
                        'savings_s': naive_wait - kds_wait,
                    })

    df = pd.DataFrame(rows)
    out_csv = "/sessions/ecstatic-trusting-meitner/mnt/APEX-MR/experiments/kds_prototype/results/coordination_kds.csv"
    df.to_csv(out_csv, index=False)

    # === Summary ===
    print(f"\nTotal pairs analyzed (survived Tier 1): {len(df)}")
    print(f"\n--- Coordination Mode 分佈 ---")
    mode_counts = df['mode'].value_counts()
    for m in ['S', 'O', 'I']:
        c = mode_counts.get(m, 0)
        pct = 100 * c / len(df) if len(df) else 0
        label = {'S': 'Sequential (明確 leader)',
                 'O': 'Overlap    (必須加 edge)',
                 'I': 'Independent (near-miss)'}[m]
        print(f"  Mode {m} — {label:30s}: {c:4d} ({pct:5.1f}%)")

    # Focus on Mode O (真需要 coordination decision)
    df_O = df[df['mode'] == 'O']
    print(f"\n--- Mode O (Overlap) 詳細 — {len(df_O)} pair ---")
    if len(df_O):
        total_naive_wait = df_O['naive_wait'].sum()
        total_kds_wait   = df_O['kds_wait'].sum()
        savings          = total_naive_wait - total_kds_wait
        pct_saved        = 100 * savings / total_naive_wait if total_naive_wait > 0 else 0
        n_flipped        = (df_O['naive_dir'] != df_O['kds_dir']).sum()

        print(f"  總 wait time (naive A→B baseline):  {total_naive_wait:.2f} s")
        print(f"  總 wait time (Coord-KDS 選最短):    {total_kds_wait:.2f} s")
        print(f"  節省 wait time:                      {savings:.2f} s ({pct_saved:.1f}%)")
        print(f"  Coord-KDS 翻轉方向 pair 數:          {n_flipped}/{len(df_O)}")

    # GT collision pair 專項
    df_gt = df[df['gt_collision']]
    print(f"\n--- GT-collision pair ({len(df_gt)}) 專項分析 ---")
    if len(df_gt):
        gt_mode = df_gt['mode'].value_counts()
        for m in ['S', 'O', 'I']:
            c = gt_mode.get(m, 0)
            print(f"  Mode {m}: {c} GT-collision pair")
        gt_O = df_gt[df_gt['mode'] == 'O']
        if len(gt_O):
            saved = (gt_O['naive_wait'] - gt_O['kds_wait']).sum()
            print(f"  GT-Mode-O pair Coord-KDS 節省 wait: {saved:.2f} s")

    print("\n" + "=" * 80)
    print(f"Saved: {out_csv}")
    print("=" * 80)
