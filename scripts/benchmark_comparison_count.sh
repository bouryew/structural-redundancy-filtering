#!/bin/bash
# ============================================================
# benchmark_comparison_count.sh
# 7/17 教授 feedback #3+#4 專用:
#   對多個 task 跑 baseline (無 KDS) vs KDS 全開, 拿比較次數對比表.
#
# 用法 (在 container 內):
#   bash /tmp/benchmark_comparison_count.sh
#
# 輸出:
#   /tmp/comparison_count_results.csv — 每 task × 每 config 一行
#   /tmp/cc_${task}_${config}.log     — 個別 log
#
# 前置條件:
#   1. adg.h/adg.cpp 已加 baseline_waypoint_pairs_ counter (7/17 patch)
#   2. adg.cpp 已 log "KDS_STATS ..." 行 (7/17 patch)
#   3. catkin build 過
# ============================================================
set -e

# 可調: 想跑哪些 task
TASKS=("${@:-cliff stairs_rotated bridge}")

# 兩個對比 config
declare -A CONFIGS
CONFIGS["baseline"]="aabb_enabled:=false"
CONFIGS["kds_full"]="aabb_enabled:=true"

RESULT_FILE="/tmp/comparison_count_results.csv"
SEED=1

echo "task,config,baseline_wp_pairs,tier1_pairs,tier2_pairs,tier3_pairs,phase2_wp_skipped,final_fcl_calls,kds_reduction_pct,total_fcl,hit,miss,tpg_build_s,type2_edges" > $RESULT_FILE

for TASK in $TASKS; do
    echo ""
    echo "==============================================="
    echo "Task: $TASK"
    echo "==============================================="

    # 先跑 lego_assign 一次 (task assignment 不受 config 影響)
    echo ">>> Step 1: lego_assign for $TASK"
    timeout 60 roslaunch apex_mr lego_assign.launch task:=$TASK || true
    sleep 2

    for CONFIG_NAME in "baseline" "kds_full"; do
        CONFIG_ARGS="${CONFIGS[$CONFIG_NAME]}"
        LOG="/tmp/cc_${TASK}_${CONFIG_NAME}.log"

        echo ""
        echo ">>> Step 2: lego.launch task=$TASK config=$CONFIG_NAME ($CONFIG_ARGS)"

        roslaunch apex_mr lego.launch \
            task:=$TASK \
            benchmark:=true \
            use_rviz:=false \
            $CONFIG_ARGS \
            planning_time_limit:=15 \
            seed:=$SEED \
            2>&1 | tee $LOG

        # 解析結果 — 新 KDS_STATS 行
        KDS_LINE=$(grep "KDS_STATS" $LOG | head -1)
        BASELINE_WP=$(echo "$KDS_LINE" | grep -oP 'baseline_wp_pairs=\K\d+' || echo "0")
        TIER1_P=$(echo "$KDS_LINE" | grep -oP 'tier1_pairs=\K\d+' || echo "0")
        TIER2_P=$(echo "$KDS_LINE" | grep -oP 'tier2_pairs=\K\d+' || echo "0")
        TIER3_P=$(echo "$KDS_LINE" | grep -oP 'tier3_pairs=\K\d+' || echo "0")
        PHASE2_SK=$(echo "$KDS_LINE" | grep -oP 'phase2_wp_skipped=\K\d+' || echo "0")
        FINAL_FCL=$(echo "$KDS_LINE" | grep -oP 'final_fcl_calls=\K\d+' || echo "0")
        REDUCTION=$(echo "$KDS_LINE" | grep -oP 'kds_reduction_pct=\K[\d.-]+' || echo "0")

        # 解析既有 stats line (sanity check + 完整資訊)
        STATS_LINE=$(grep "Collision check stats" $LOG | head -1)
        TOTAL=$(echo "$STATS_LINE" | grep -oP 'total=\K\d+' || echo "?")
        HIT=$(echo "$STATS_LINE" | grep -oP 'hit=\K\d+' || echo "?")
        MISS=$(echo "$STATS_LINE" | grep -oP 'miss=\K\d+' || echo "?")

        # ADG init time + type2 edges
        ADG_LINE=$(grep "ADG initialized with" $LOG | head -1)
        TYPE2=$(echo "$ADG_LINE" | grep -oP '\d+(?= type 2 edges)' || echo "?")
        BUILD_S=$(echo "$ADG_LINE" | grep -oP '[\d.]+(?=s$)' || echo "?")

        echo "$TASK,$CONFIG_NAME,$BASELINE_WP,$TIER1_P,$TIER2_P,$TIER3_P,$PHASE2_SK,$FINAL_FCL,$REDUCTION,$TOTAL,$HIT,$MISS,$BUILD_S,$TYPE2" >> $RESULT_FILE
        echo ">>> $TASK [$CONFIG_NAME]: baseline_wp=$BASELINE_WP → final_fcl=$FINAL_FCL (reduction=${REDUCTION}%)"

        sleep 2
    done
done

echo ""
echo "==============================================="
echo "完成! 結果表:"
echo "==============================================="
cat $RESULT_FILE | column -t -s,

echo ""
echo "==============================================="
echo "比較次數對比 (跟教授 report 的核心表):"
echo "==============================================="
python3 <<PYEOF
import csv
with open("$RESULT_FILE") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# Group by task
tasks = {}
for row in rows:
    t = row['task']
    if t not in tasks:
        tasks[t] = {}
    tasks[t][row['config']] = row

print(f"{'Task':<20} {'Baseline FCL':>12} {'KDS FCL':>12} {'縮減':>12} {'縮減率':>10}")
print("-" * 70)
for task, cfgs in tasks.items():
    if 'baseline' in cfgs and 'kds_full' in cfgs:
        try:
            base = int(cfgs['baseline']['final_fcl_calls'])
            kds = int(cfgs['kds_full']['final_fcl_calls'])
            diff = base - kds
            pct = 100.0 * diff / base if base > 0 else 0
            print(f"{task:<20} {base:>12,} {kds:>12,} {diff:>12,} {pct:>9.1f}%")
        except (ValueError, ZeroDivisionError):
            print(f"{task:<20} (parse error)")
PYEOF
