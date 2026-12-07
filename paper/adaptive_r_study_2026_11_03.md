# Adaptive Per-Link Capsule Radius · 2026-11-03

## 目標

Fix 現有 soundness bug: 在 r=0.08 固定時, 1381 pairs 有 2 unsound (都在 T3).

**Hypothesis**: 若 r 針對每個 link 自適應 (基於 URDF link 實際 geometry), 可以在**維持 prune rate**的同時**消除 unsound**.

## 現狀 baseline (10/19 跑過)

| r (fixed) | Pruned | Unsound | Soundness rate |
|---|---|---|---|
| 0.08 | 69.2% (956/1381) | 2 | 99.86% |
| 0.10 | 66.0% (912/1381) | 0 | 100% |

**問題**: 要 100% sound 必須犧牲 3.2% prune rate. **adaptive r 希望兩全**.

## Approach 設計

### Panda 7-DoF link capsule 粗估 (從 URDF, 待驗證)
每個 link 的 enclosing capsule 粗估半徑:
- link 0 (base + joint 0): ~0.10m (base 寬)
- link 1-2 (shoulder/upper arm): ~0.09m
- link 3-4 (elbow/forearm): ~0.07m
- link 5-6 (wrist): ~0.06m
- link 7 (gripper): ~0.08m (gripper 寬)
- flange tip: ~0.05m

**兩 link 做 overlap check 時用 r_a + r_b 作為 inflation**.

### Implementation plan

1. **cascade.h**: 加 `std::array<double, 9> per_link_radii` 到 `KineticCascadeConfig`
2. **cascade.cpp**: Tier 3 的 link-pair check 用 r_a + r_b 替代固定 2*r
3. **bench_soundness_large.cpp**: 加 `--adaptive-r` flag
4. **測試**: 跑 1381 pairs, 看 unsound 數
5. **對照**: fixed 0.08, fixed 0.10, adaptive

## Deliverable

- 1 個新 bench script (bench_soundness_adaptive.cpp)
- 1 個新 row 進 §4.10 soundness table
- `__init__.md` entry record methodology

## 記錄 · 進度

**2026-11-03 10:00**: 開始, 探現有 code structure

**2026-11-03 10:30**: 讀 cascade.cpp 發現**更深問題**

**T3 cascade 用 POINT-based AABB** (9 個 link joint origin 各一個 AABB)
**Ground truth 用 SEGMENT-based capsule** (8 segment, 做 segment-segment distance)

這 2 個 granularity 不同! 可能是 2 unsound 的真實原因:
- Cascade 的 point AABB 不 cover segment 中段
- Collision 若發生在 segment 中段 (非 endpoint 附近), cascade 可能漏掉

### 範例
- Arm A: 2 個 link point 在 (0,0,0) 跟 (0.3,0,0) · segment 長 30cm
- Arm B: 1 個 link point 在 (0.15, 0.01, 0) · 距兩 endpoint 都 15cm (遠)
- 但距 segment 中段只 1cm → **真的碰撞但 point AABB 看不到**

### 這意味
Adaptive r (per-link 不同 r) **不會 fundamentally 解決** 這個 bug, 只能減緩.

**真正的 fix**: T3 改用 **segment-based AABB** (每個 link 的 capsule swept volume AABB).

### 兩種修法比較

| | Adaptive r (quick) | Segment-based T3 (correct) |
|---|---|---|
| Code change | 小 (已完成大部分) | 大 (重寫 compute_activity_geometry T3 部分) |
| 消除 2 unsound 的機率 | 不確定, 可能部分 | 高機率消除 |
| 效果來源 | 給某些 link 更大 r | 從根本上 cover 整個 segment |
| 影響 paper 章節 | §4.10 一個 row 更新 | §3.5 要改架構, §4 tier3 數字可能變 |
| 時間 | 1 小時 (已 code 完) | 3-5 小時 |

### 決策點

**先做 adaptive r 跑實驗看效果**, 若有改善但沒完全消除, 再做 segment-based.

**2026-11-03 10:45**: cascade.h 跟 cascade.cpp 已加 per_link_radii 支援. 下一步寫 bench script.

**2026-11-03 11:00**: bench_soundness_adaptive.cpp 跑完 · **結果反而更糟**

| 設定 | Pruned | Unsound |
|---|---|---|
| Fixed r=0.08 | 69.2% | 2 |
| Fixed r=0.10 | 66.0% | 0 |
| **Adaptive (per-link)** | **69.0%** | **4** |

**結論**: adaptive r 不但沒 fix bug, 反而**暴露更多**. 原因:
- GT 現在用更大的 per-link r (gripper 0.10, shoulder 0.095 等)
- GT 看到的 collision 從 340 (fixed 0.08) 變 390 (adaptive)
- 但 cascade T3 還是 point-based, 中段 collision 更多就漏更多

**Root cause 真的是 point-vs-segment granularity mismatch**.

### 下一步 · Segment-based T3 refactor

把 T3 從 "9 個 point AABB per waypoint" 改成 "8 個 segment AABB per waypoint". 每個 segment AABB = bounding box 兩個 endpoint + inflate by max(兩 endpoint radius).

這個改動:
- 保證 cover 整個 capsule swept volume (包括中段)
- 可能損失一些 prune rate (AABB 更大)
- Paper §3.5 要改: "81 link pairs" → "64 segment pairs"

需要改的 code:
- cascade.h: `ActivityGeometry::link_per_wp` 可能要重命名為 `segment_per_wp`, 大小 8 instead of 9
- cascade.cpp: `compute_activity_geometry` T3 部分重寫
- cascade.cpp: Tier 3 cascade_filter 的 kinetic walk 可能也要調 (若有 per-link event logic)
- bench_soundness_adaptive.cpp 可以沿用 (會自動用新的 T3)

**2026-11-03 11:30**: Refactor 完成 · segment-based T3

**結果 ✅ SUCCESS**:
| 設定 | Pruned | Unsound |
|---|---|---|
| r=0.08 + point-based (舊 paper) | 69.2% | 2 at T3 |
| r=0.08 + segment-based (新) | **65.8%** | **0** |
| adaptive + segment-based | **63.8%** | **0** |

Soundness bug **真的 fix**. Cost 損失 3.4-5.4% prune rate.

**Design 說明**:
- 每個 arm per waypoint 存 **8 個 segment AABB** (之前 9 個 point AABB)
- 每個 segment AABB = `bounding box(p_s, p_{s+1}) 擴張 max(r_s, r_{s+1})`
- 這 correctly cover 整個 capsule swept volume (包括中段)
- 自動 sound by construction (假設 r 選夠大)

**Code change**:
- cascade.cpp `compute_activity_geometry` Tier 3 block (改 9 point → 8 segment)
- cascade.cpp `cascade_filter` Tier 3: 用 `link_per_wp[0].size()` auto-detect L (= 8)
- cascade.h: 保持 per_link_radii 支援 (9 個 link endpoint radius, segment 用 max of neighbors)

**Ripple effect** (**paper 需更新**):
- §3.5: "81 link pairs" → "64 segment pairs"
- §4.4: T3 events/walk 跟 upper bound 要 re-run 更新
- §4.5: scaling T3 events 要 re-run
- §4.6: ablation T3 marginal 可能變 (segment 更保守)
- §4.10: **✅ 這個改善的 story**




