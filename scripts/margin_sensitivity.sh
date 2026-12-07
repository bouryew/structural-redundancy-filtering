#!/bin/bash
# ============================================================
# margin_sensitivity.sh
# 對 cliff 任務跑多個 AABB margin 值,找出 Type-2 邊開始下降的臨界點。
#
# 用法(在 container 內):
#   bash /tmp/margin_sensitivity.sh
#
# 輸出:
#   /tmp/margin_results.csv  — 含每個 margin 的 Type-2 邊、碰撞次數、box_filtered
#   /tmp/margin_*.log        — 個別 log
#
# 前置條件:
#   1. adg.cpp 已改為從 ROS param 讀取 aabb_margin / aabb_enabled
#   2. lego.launch 已加 <arg> 跟 <param> 宣告 aabb_margin 跟 aabb_enabled
#   3. catkin build 過
# ============================================================
set -e

TASK="${TASK:-cliff}"
MARGINS=(0.0 0.05 0.1 0.15 0.2 0.3 0.5)
RESULT_FILE="/tmp/margin_results.csv"

echo "task,margin,type2_edges,total_checks,hit,miss,miss_rate,box_filtered,tpg_build_s" > $RESULT_FILE

# 先跑 lego_assign(只需一次,因為 task assignment 不受 margin 影響)
echo "==========================================="
echo "Step 1: lego_assign(只跑一次,各 margin 共用)"
echo "==========================================="
timeout 60 roslaunch apex_mr lego_assign.launch task:=$TASK || true
sleep 2

# 對每個 margin 跑一次 lego.launch
for MARGIN in "${MARGINS[@]}"; do
    echo ""
    echo "==========================================="
    echo "Step 2: lego.launch with margin=$MARGIN"
    echo "==========================================="
    LOG="/tmp/margin_${TASK}_m${MARGIN}.log"

    roslaunch apex_mr lego.launch \
        task:=$TASK \
        benchmark:=true \
        use_rviz:=false \
        aabb_enabled:=true \
        aabb_margin:=$MARGIN \
        planning_time_limit:=15 \
        seed:=1 \
        2>&1 | tee $LOG

    # 解析結果
    ADG_LINE=$(grep "ADG initialized with" $LOG | head -1)
    STATS_LINE=$(grep "Collision check stats" $LOG | head -1)
    FILTERED_LINE=$(grep "AABB pre-filter: box_filtered_pairs" $LOG | head -1)

    TYPE2=$(echo "$ADG_LINE" | grep -oP '\d+(?= type 2 edges)' || echo "?")
    BUILD_S=$(echo "$ADG_LINE" | grep -oP '[\d.]+(?=s$)' || echo "?")
    TOTAL=$(echo "$STATS_LINE" | grep -oP 'total=\K\d+' || echo "?")
    HIT=$(echo "$STATS_LINE" | grep -oP 'hit=\K\d+' || echo "?")
    MISS=$(echo "$STATS_LINE" | grep -oP 'miss=\K\d+' || echo "?")
    MISS_RATE=$(echo "$STATS_LINE" | grep -oP 'miss_rate=\K[\d.]+' || echo "?")
    FILTERED=$(echo "$FILTERED_LINE" | grep -oP 'box_filtered_pairs=\K\d+' || echo "?")

    echo "$TASK,$MARGIN,$TYPE2,$TOTAL,$HIT,$MISS,$MISS_RATE,$FILTERED,$BUILD_S" >> $RESULT_FILE
    echo ">>> margin=$MARGIN | Type-2=$TYPE2 | total=$TOTAL | filtered=$FILTERED"

    sleep 2
done

echo ""
echo "==========================================="
echo "完成!結果:"
echo "==========================================="
cat $RESULT_FILE | column -t -s,
