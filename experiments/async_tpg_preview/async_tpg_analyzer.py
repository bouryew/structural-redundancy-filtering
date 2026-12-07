"""
Async TPG Execution Preview Analyzer
====================================
目的: 模擬 async execution 加速預估 (preliminary, 不動原 code)

用法:
  1. 準備 activity_schedule.csv (格式見下面)
  2. python async_tpg_analyzer.py activity_schedule.csv
  3. 輸出: sync_time, async_time, speedup, sync_wait 佔比

Activity Schedule CSV 格式:
  arm_id, activity_id, duration_ms, dependency_activity_id (type-2, 若無填空)

  範例:
    arm_id, activity_id, duration_ms, dep_activity_id
    A, A1, 1000,
    A, A2, 800, B1
    B, B1, 1200,
    B, B2, 900, A2

意思:
  arm A 執行 A1 (1 秒), 然後 A2 (0.8 秒, 但要等 B1 完成)
  arm B 執行 B1 (1.2 秒), 然後 B2 (0.9 秒, 但要等 A2 完成)
"""

import csv
import sys
from collections import defaultdict


def load_activity_schedule(csv_path):
    """讀 activity schedule CSV"""
    activities = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            activities.append({
                'arm': row['arm_id'].strip(),
                'id': row['activity_id'].strip(),
                'duration': float(row['duration_ms'].strip()),
                'dep': row['dep_activity_id'].strip() or None
            })
    return activities


def simulate_sync(activities):
    """
    模擬同步 TPG 執行:
      每 activity 開始前, 等所有 type-2 predecessor 完成

    Returns: 總執行時間 (ms)
    """
    finish_time = {}   # activity_id -> finish time
    arm_ready = defaultdict(float)  # arm -> next available time

    # 假設 activity 依序執行 (per-arm)
    for act in activities:
        # 等 arm 上一個 activity 結束
        start = arm_ready[act['arm']]
        # 若有 type-2 依賴, 也要等對方 activity 完成
        if act['dep'] and act['dep'] in finish_time:
            start = max(start, finish_time[act['dep']])
        # 執行
        end = start + act['duration']
        finish_time[act['id']] = end
        arm_ready[act['arm']] = end

    return max(arm_ready.values())  # 最晚結束的 arm


def simulate_async_kds(activities, kds_skip_ratio=0.5):
    """
    模擬 async execution (KDS-driven):
      對於 type-2 dep, 用 KDS event queue 判斷是否真的需要等
      kds_skip_ratio = KDS 篩掉「假 sync」的比例
      (例如 0.5 = 50% 的 type-2 dep 實際上不需 sync, KDS 幫忙 skip)

    Returns: 總執行時間 (ms)
    """
    finish_time = {}
    arm_ready = defaultdict(float)

    for act in activities:
        start = arm_ready[act['arm']]

        # 若有 type-2 dep, 用 kds_skip_ratio 決定要不要真的等
        if act['dep'] and act['dep'] in finish_time:
            # KDS 判斷: skip_ratio 機率認為「不需 sync」
            # 這裡簡化為: 平均 dep wait time × (1 - skip_ratio)
            dep_finish = finish_time[act['dep']]
            actual_wait_needed = max(0, dep_finish - start)
            reduced_wait = actual_wait_needed * (1 - kds_skip_ratio)
            start = start + reduced_wait

        end = start + act['duration']
        finish_time[act['id']] = end
        arm_ready[act['arm']] = end

    return max(arm_ready.values())


def analyze(csv_path, kds_skip_ratios=[0.3, 0.5, 0.7]):
    """跑分析並印結果"""
    activities = load_activity_schedule(csv_path)
    n_type2 = sum(1 for a in activities if a['dep'])

    sync_time = simulate_sync(activities)

    print(f"\n=== Async TPG Preview: {csv_path} ===")
    print(f"總 activity 數: {len(activities)}")
    print(f"Type-2 依賴數: {n_type2}")
    print(f"Sync 執行時間: {sync_time:.1f} ms\n")

    print(f"{'KDS skip ratio':<20} {'Async time':<15} {'Speedup':<10} {'Sync-wait 減少':<15}")
    print(f"{'-'*60}")
    for ratio in kds_skip_ratios:
        async_time = simulate_async_kds(activities, ratio)
        speedup = sync_time / async_time
        reduction = (1 - async_time/sync_time) * 100
        print(f"{ratio*100:>6.0f}% skip{'':<8} {async_time:>8.1f} ms{'':<3} {speedup:>5.2f}x{'':<2} {reduction:>6.1f}%")
    print()


def generate_synthetic_data(output_path, n_arms=2, n_activities_per_arm=10, avg_duration=1000, dep_ratio=0.5):
    """
    生成 synthetic activity schedule (若沒真實資料先用這個測試)
    """
    import random
    random.seed(42)

    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['arm_id', 'activity_id', 'duration_ms', 'dep_activity_id'])

        arm_names = ['A', 'B', 'C', 'D'][:n_arms]
        all_ids = []
        for arm in arm_names:
            for i in range(n_activities_per_arm):
                act_id = f"{arm}{i+1}"
                duration = avg_duration * (0.5 + random.random())
                # 隨機挑 dep_ratio 比例的 activity 有 type-2 dep
                dep = ''
                if random.random() < dep_ratio and len(all_ids) > 0:
                    # 從別的 arm 挑一個 activity 當 dep
                    other_arm_ids = [a for a in all_ids if not a.startswith(arm)]
                    if other_arm_ids:
                        dep = random.choice(other_arm_ids)
                writer.writerow([arm, act_id, f"{duration:.0f}", dep])
                all_ids.append(act_id)

    print(f"Generated synthetic data: {output_path}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        print("\n沒給 CSV, 生成 synthetic data 並跑 demo...\n")
        generate_synthetic_data('/tmp/synthetic_schedule.csv', n_arms=2, n_activities_per_arm=15)
        analyze('/tmp/synthetic_schedule.csv')
        print("\n若要用你自己資料, 準備 activity_schedule.csv 依格式, 再跑:")
        print("  python async_tpg_analyzer.py your_schedule.csv")
    else:
        analyze(sys.argv[1])
