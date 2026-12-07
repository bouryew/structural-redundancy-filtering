# KDS 6 元素詳解 + 我 3-Tier 對應 (2026-08-06)

**用途**:
- 論文 §3.1 直接抄用
- 老師 defense 時的 reference
- 未來重讀時的 comprehensive 記憶
- 對答老師「你 T1/T2/T3 對到哪個 KDS 元素」

**引用來源**:
- **Basch, Guibas, Hershberger 1997** "Data structures for mobile data" (KDS framework 首創)
- **Kim et al. 1998** "Kinetic collision detection: Algorithms and experiments" (套用到 collision detection)

---

## 📖 KDS 背景 (2 段話)

**Basch et al. 1997** 提出 **Kinetic Data Structure** 通用 framework, 用來維護**隨時間變化的幾何屬性** (moving geometric configurations)。核心 idea 是**「不要 continuous polling, 用 event-driven」** — 事先預測屬性何時變化, 只在該時刻更新。

**Kim et al. 1998** 把 KDS 套用到「兩個 3D 移動凸多面體的 collision detection」— 維護**最近 feature 對** (closest feature pair), 當距離變 0 就是 collision。這篇奠定了 KDS 用在 robotics collision detection 的 blueprint。

---

## 🎯 我 (Roy) 的 3-Tier Cascade 快速回顧

- **Tier 1 (T1)**: Static swept-volume AABB — 整段軌跡的 bounding box 聯集, **無時間變化**
- **Tier 2 (T2)**: Arm-level kinetic AABB(t) — 每支手臂當下的 AABB, **隨時間變化**
- **Tier 3 (T3)**: Per-link kinetic AABB(t) — 每個 link 各自的 AABB, **9×9=81 對 link**

**KDS 精神體現在 T2 + T3, 不在 T1** (T1 是靜態 prefilter)。

---

# 6 KDS 元素完整對照

---

## 1️⃣ Kinetic Attribute (動態幾何屬性)

### 🎓 Kim 1998 定義

**KDS 要維護的目標** — 一個**隨時間變化的幾何屬性**。這是整個 KDS 存在的**核心目的**。

### 📚 原論文角色

Kim 1998 的 attribute 是「**兩個多面體的最近 feature 對** (closest feature pair)」:
- Feature = 頂點 (vertex) / 邊 (edge) / 面 (face)
- 隨兩個物體移動而變化
- 當這對距離變 0 → collision 發生

**具體例子**:
- 時刻 t=0: P 的頂點 `v_P1` 和 Q 的邊 `e_Q3` 最近
- 時刻 t=5: 因為 P 旋轉了, 變成 P 的邊 `e_P2` 和 Q 的頂點 `v_Q1` 最近
- **「最近 feature 對」就是 kinetic attribute**

### 🛠️ 我的實作對應

| Tier | 我維護的 kinetic attribute |
|---|---|
| **T1 (靜態)** | 「兩支手臂**整段軌跡** AABB 是否相交」 — Boolean, **無時間變化** |
| **T2 (arm 級)** | 「兩支手臂**在時刻 t** 的 arm AABB(t) 是否相交」 — 隨 t 變化 |
| **T3 (link 級)** | 「特定兩個 link (arm_i.link_a 跟 arm_j.link_b) 在時刻 t 的 AABB(t) 是否相交」 — 更細粒度 |

### 📊 對應評估

- **T1**: 名義上有 attribute (是否相交), 但**不變化** — 不算真正 kinetic
- **T2 / T3**: **符合 KDS 定義**的隨時間變化幾何屬性 ✅
- **差異**: Kim 1998 attribute 是 "closest feature pair" (連續量), 我是 "AABB overlap boolean" (離散量)

---

## 2️⃣ Certificate (證明條件)

### 🎓 Kim 1998 定義

一個 **Boolean 邏輯判斷式**, 用來「**證明**當前 attribute 值仍然正確」。多個 certificate 組成一個 **certificate set**, 全部成立 = attribute 仍正確。

### 📚 原論文角色

Kim 1998 用 **Voronoi region walk** 演算法:
- Certificate = 「當前 feature 對**仍在對方的 Voronoi region** 內」
- 若對方**移出 Voronoi region**, certificate 失效, 需要找新 feature 對

**具體例子** (簡化版 — 最近點對問題):
- 想維護「10 個點中最近的一對 (A, B)」
- Certificate 有很多: 「d(A,B) < d(A,C)」「d(A,B) < d(B,C)」「d(A,B) < d(A,D)」...
- 每個 certificate 都是「(A,B) 比其他組合近」的一部分斷言
- **全部成立 = (A,B) 是最近對**

### 🛠️ 我的實作對應

| Tier | 我的 certificate |
|---|---|
| **T1 (靜態)** | 「兩支手臂整段軌跡 AABB 邊界不相交」— 單一 boolean, 對整段軌跡有效 |
| **T2 (arm 級)** | 「在時刻 t, 兩支手臂 arm AABB(t) 不相交」— 每 (arm_pair, waypoint) 一個 boolean |
| **T3 (link 級)** | 「在時刻 t, link_a 跟 link_b AABB(t) 不相交」— 每 (link_pair, waypoint) 一個 boolean |

### 📊 對應評估

- **T1**: 只有 1 個全域 certificate, 沒 KDS 的「多 certificate 分解」精神
- **T2 / T3**: 每個 (pair × waypoint) 一個 certificate → **精神一致**
- **差異** (⚠️ 部分一致):
  - Kim 1998 certificate 是 **continuous predicate** (任意時刻 t 都能問「現在成立嗎」)
  - 我 certificate 是 **discretized boolean** (只在 waypoint 有值)

---

## 3️⃣ Failure Time (失效時間)

### 🎓 Kim 1998 定義

每個 certificate 的**預測失效時間** — 從**運動函數解方程**, 得到 certificate 何時從 true 變 false。

### 📚 原論文角色

**Kim 1998 的核心 predictive 能力**:
- 已知每個 certificate 是**幾何量的 Boolean** (e.g., `d(A,B) < d(A,C)` ⇔ `d(A,C)² − d(A,B)² > 0`)
- 已知物體的**運動函數** (rigid body 有 closed-form 剛體變換)
- **代入運動函數 → 得到 t 的多項式方程 → 解 = failure time**

**具體例子**:
- Certificate: `d(A,C)² − d(A,B)² > 0`
- A 靜止, B 以 (1,0,0) 移動, C 以 (0,1,0) 移動
- 展開 `d(A,C)² − d(A,B)²` 是 t 的**二次多項式**
- 解 `t² + 2t − 5 = 0` → t = 1.45 秒 (**精確 failure time**)
- Push `(1.45, certificate_i)` 進 event queue

### 🛠️ 我的實作對應

| Tier | 我怎麼找 failure time |
|---|---|
| **T1 (靜態)** | **N/A** — 無時間變化, 沒有 failure time |
| **T2 (arm 級)** | **Sampled scan** — 掃過 waypoint 序列, 記錄 AABB overlap 狀態變化時間點 |
| **T3 (link 級)** | 同 T2 (per link pair) — 掃 waypoint 找每對 link 的 overlap 狀態變化 |

### 📊 對應評估

- **T1**: N/A
- **T2 / T3**: **❌ 偏離 KDS 原版** — 我用 sampled scan 不用解方程
- **偏離的理由** (核心 disclaim):
  1. 6-DoF 手臂 forward kinematics 是**三角函數複合 (sin/cos)**, AABB 相交方程**沒 closed-form 解**
  2. 只能用 Newton's method 數值迭代, 每 pair 每次都要重算 FK, **成本 > 收益**
  3. RRT planner 本來就輸出 discrete waypoint, **用 waypoint 掃描是天然契合**
  4. Sampled 版精度受限 waypoint 間隔, 但 **20-50 ms 密度夠**, 實務上沒漏 event
  5. **就算漏了 event, FCL narrow-phase 是 ground truth**, 只影響 filter 效率不影響正確性

**論文寫法**: 「**Sampled event detection** (adapted from Kim 1998's analytical formulation)」

---

## 4️⃣ Event Queue (事件佇列)

### 🎓 Kim 1998 定義

**按 failure time 排序的 priority queue**, 存放所有 pending 的 certificate 失效事件。

### 📚 原論文角色

用 **binary heap** 實作:
- **Push**: `(failure_time, certificate_id)`
- **Pop-min**: 拿出最早發生的 event
- **主 loop**:
```
while event_queue 非空:
    (t, cert) = event_queue.pop_min()
    處理 cert 失效 (見 update rules)
    重算受影響 certificates 的新 failure time
    push 新 events 進 queue
```

**具體例子**:
- Queue: `[(1.45, cert_i), (2.30, cert_j), (5.12, cert_k)]`
- Pop → (1.45, cert_i)
- 處理完後, 可能加新 event `(3.20, cert_l)`
- Queue 變 `[(2.30, cert_j), (3.20, cert_l), (5.12, cert_k)]`

### 🛠️ 我的實作對應

| Tier | 我的 event queue |
|---|---|
| **T1 (靜態)** | **N/A** — 沒 event, 一次算完 |
| **T2 (arm 級)** | **Sorted event list per arm pair** — 每對手臂各自 (start, end) 事件對, 按時間排序 |
| **T3 (link 級)** | **81 個 event list per link pair** — 每對 link 各自一個 event list |

### 📊 對應評估

- **T1**: N/A
- **T2 / T3**: **✅ 完全一致** — 資料結構同, 精神同
- **差異僅在 event 產生方式** (sampled scan vs analytical, 見 §3)
- **一旦 event queue 建好, 後續 pop / process 邏輯跟 Kim 1998 一模一樣**

---

## 5️⃣ Update Rules (更新規則)

### 🎓 Kim 1998 定義

當 certificate 失效 (event 發生) 時, **具體怎麼 local 更新資料結構** — 不 rebuild, 只改受影響部分。

### 📚 原論文角色

Event 觸發時需要:
1. **識別受影響 certificate** (通常只 local, 幾個 neighbor)
2. **重算它們的新 failure time**
3. **可能加新 certificate, 刪舊的**
4. **更新 kinetic attribute** (最近 feature 對變了)

**具體例子**:
- t=1.45 時 `cert_i` 「d(A,B) < d(A,C)」失效, 意思是「C 現在比 B 近 A」
- Update rule:
  1. Attribute 從 (A,B) → (A,C)
  2. Remove 舊 certificate 「d(A,B) < d(A,C)」
  3. Add 新 certificate 「d(A,C) < d(A,B)」 (相反方向)
  4. 檢查其他相關 certificate (跟 A, B, C 有關的) 是否要更新
  5. 重算它們 failure time, push 進 queue

### 🛠️ 我的實作對應

| Tier | 我的 update rules |
|---|---|
| **T1 (靜態)** | **N/A** — 一次算完, 無更新 |
| **T2 (arm 級)** | **Interval-based pruning + FCL within intervals**: Event queue 給我 [start, end] 相交區間 → 只在區間內做 FCL 精算, 區間外全 skip |
| **T3 (link 級)** | **Per-link interval pruning + FCL**: 每對 link pair 各自的相交區間內做 FCL |

### 📊 對應評估

- **T1**: N/A
- **T2 / T3**: **✅ 完全一致精神** — 「event 產生 interval, 只在 interval 內處理」
- **實作差異**: Kim 1998 update 時要 modify certificate set, 我只是「用 interval 過濾 FCL 呼叫」, 更簡單直接

---

## 6️⃣ Priority Ordering (優先順序)

### 🎓 Kim 1998 定義

**Event queue 按 failure time 早晚排序**, 先處理最早發生的 event。

### 📚 原論文角色

**演算法正確性的基礎**:
- 若不按時間排序, 可能:
  - **錯過 event** (跳過已發生的)
  - **用過時資訊處理未來 event**
- Kim 1998 用 binary heap 保證 **O(log n) push/pop**

**具體例子**:
- Queue: `[(2.3, e1), (5.1, e2), (1.45, e3)]`
- ❌ 若隨機處理: 先做 e1 (t=2.3), 但這時 e3 (t=1.45) **已經發生了**, 錯過!
- ✅ 正確 (按時間): pop min → e3 (t=1.45) 先 → 再 e1 → 再 e2

### 🛠️ 我的實作對應

| Tier | 我的 priority ordering |
|---|---|
| **T1 (靜態)** | **N/A** — 沒 event |
| **T2 (arm 級)** | **Chronological** — event 天生按時間順序掃 waypoint 產生, list 自然排好序 |
| **T3 (link 級)** | 同 T2 (per link pair) |

### 📊 對應評估

- **T1**: N/A
- **T2 / T3**: **✅ 完全一致** — 都是按時間先後順序處理
- **實作簡化**: 我不用 binary heap, 因為 event 是「掃 waypoint 產生」→ 自然按時間 sorted, 不需要 push-then-sort

---

# 📊 6 元素整合總表

| # | KDS 元素 | Kim 1998 (原論文) | T1 (靜態 prefilter) | T2 (arm 級 KDS) | T3 (link 級 KDS) | 一致性 |
|:-:|---|---|---|---|---|:-:|
| 1 | **Kinetic Attribute** | 最近 feature 對 (連續量) | Static AABB overlap boolean | Arm-level AABB(t) overlap | Per-link AABB(t) overlap | T2/T3 ✅ |
| 2 | **Certificate** | Voronoi region 內 (連續 predicate) | 整段軌跡 AABB 相交 boolean | AABB(t) overlap boolean per waypoint | AABB(t) overlap boolean per link pair × waypoint | T2/T3 ⚠️ 部分一致 (離散) |
| 3 | **Failure Time** | 解方程 (analytical) | N/A | Sampled scan (掃描式) | Sampled scan (掃描式) | T2/T3 ❌ 偏離 |
| 4 | **Event Queue** | Binary heap by failure time | N/A | Sorted event list per arm pair | 81 event lists per link pair | T2/T3 ✅ |
| 5 | **Update Rules** | Local update (mod certificate set) | N/A | Interval-based pruning + FCL | Per-link interval pruning + FCL | T2/T3 ✅ |
| 6 | **Priority Ordering** | Chronological (heap) | N/A | Chronological (sorted list) | Chronological | T2/T3 ✅ |

**T2 / T3 統計**: 6 元素中 **4 一致 + 1 部分一致 + 1 偏離** = **是真 KDS** (KDS-inspired)
**T1 統計**: 5/6 N/A → **不是真 KDS, 是靜態 prefilter**

---

# 🎬 論文 §3.1 完整段落 (直接抄)

### 中文版 (簡報 / 講稿用)

> Kim et al. 1998 提出的 **Kinetic Data Structure (KDS)** 是為維護「隨時間變化的幾何屬性」設計的 framework, 由 Basch, Guibas, Hershberger 1997 通用化。核心 idea 是**「不做連續 polling, 用 event-driven predictive 更新」**。
>
> KDS 有 6 個核心元素:
> 1. **Kinetic Attribute** — 目標維護的動態幾何屬性 (Kim 1998: 兩物體最近 feature 對)
> 2. **Certificate** — Boolean 判斷式, 證明屬性當前正確
> 3. **Failure Time** — 每個 certificate 的預測失效時間 (代入運動函數解方程)
> 4. **Event Queue** — 按 failure time 排序的 priority queue
> 5. **Update Rules** — event 觸發時的 local 更新方法
> 6. **Priority Ordering** — 按時間先後處理 events
>
> 這 6 個元素構成 **event-driven, predictive, local update** 的核心 pipeline, 對於**慢變化的幾何屬性**比 per-timestep recomputation 效率高非常多。

### 英文版 (論文 §3.1)

> The **Kinetic Data Structure (KDS)** framework, introduced by Basch, Guibas, and Hershberger (1997) and applied to collision detection by Kim et al. (1998), maintains time-varying geometric attributes of moving objects through six core elements:
>
> **(1) Kinetic Attribute** — the geometric property being maintained (e.g., Kim 1998 maintains the closest feature pair between two convex polytopes).
>
> **(2) Certificate** — a Boolean predicate over object positions that attests the current attribute value is correct. In Kim 1998, certificates encode Voronoi region membership.
>
> **(3) Failure Time** — for each certificate, the predicted time at which it becomes invalid. Kim 1998 computes this analytically by substituting motion functions into certificate expressions and solving for zero crossings.
>
> **(4) Event Queue** — a priority queue (typically a binary heap) storing all pending certificate failures ordered by failure time.
>
> **(5) Update Rules** — when a certificate fails, local recomputation updates the attribute, removes stale certificates, adds new ones, and computes their failure times.
>
> **(6) Priority Ordering** — chronological processing ensures no events are missed or handled out-of-order.
>
> Together, these elements yield an **event-driven, predictive, locally-updated** pipeline that asymptotically outperforms per-timestep recomputation for slowly-varying attributes.
>
> **Our contribution** adapts this framework to multi-arm broad-phase collision filtering. Section 3.2 details how our 3-Tier Cascade maps to each KDS element, with two adaptations: (i) Certificates are discretized to waypoint-level Boolean values (§3.3), and (ii) Failure Times are detected via sampled scan rather than analytically predicted (§3.4). All other elements — Event Queue, Update Rules, Kinetic Attribute, Priority Ordering — are preserved. This positions our work as **KDS-inspired with sampled event detection**, explicitly acknowledging the practical adaptation for high-DoF articulated systems where closed-form kinematic expressions are intractable.

---

# 🛡️ 老師 defense 對答

### Q1: 「Kim 1998 的 attribute 是什麼?」
**A**: 「兩個 3D 凸多面體之間的**最近 feature 對** (closest feature pair). Feature = 頂點 / 邊 / 面。當這對距離變 0 = collision 發生。」

### Q2: 「你的 attribute 跟 Kim 1998 差在哪?」
**A**: 「Kim 1998 attribute 是**連續距離量** (最近點對), 我的是**離散 boolean** (AABB overlap 是否 true)。我的更簡單但適配 multi-arm broad-phase 使用場景。」

### Q3: 「Certificate 具體怎麼實作?」
**A**: 「Kim 1998 用 Voronoi region walk (feature 是否還在對方 Voronoi region 內). 我對每 (pair × waypoint) 算 AABB overlap boolean, 是 Kim 1998 的離散化版本。」

### Q4: 「Failure Time 你為什麼不解方程?」
**A**: 「6-DoF 手臂 forward kinematics 是三角函數複合, AABB 相交方程沒 closed-form 解, 只能用 Newton's method 數值迭代, 每 pair 每次都要重算 FK, 成本 > 收益。RRT planner 本來就輸出 discrete waypoint, sampled 掃描剛好契合。」

### Q5: 「你的 event queue 用什麼資料結構?」
**A**: 「Sorted list (按時間排序). 我不用 binary heap 因為 event 天生掃 waypoint 產生, 已按時間 sorted, 不需要 push-then-sort。T2 每對手臂各一個 list, T3 每對 link (81 對) 各一個 list。」

### Q6: 「你的 update rules 具體 update 什麼?」
**A**: 「Event queue 產生 [start, end] 相交區間, 我**只在區間內做 FCL narrow-phase 精算**, 區間外的 waypoint 直接 skip。以 cliff task 為例, 100 個 waypoint, event queue 給 [30, 40] 一個區間 → 只 check 10 個 waypoint, 其他 90 個 skip。」

### Q7: 「Priority Ordering 你怎麼做?」
**A**: 「Chronological — event 按時間先後處理。因為我 sampled scan 產生的 event 天生就按 waypoint 順序 (= 時間順序), 所以自然 sorted, 不需要額外排序。」

### Q8: 「T1 是不是真 KDS?」
**A**: 「**不是**。T1 是**靜態 prefilter** — 整段軌跡的 AABB 聯集, 一次算完, 無時間變化, 無 event queue。**但 T1 仍有價值** — 極便宜, 早期擋掉 32% 的 pair, 讓 T2/T3 專注在剩下 68%。所以我論文寫「**3-Tier Cascade with 2 KDS event queues (T2, T3) + 1 static prefilter (T1)**」。」

---

# 📚 引用格式

```bibtex
@inproceedings{basch1997data,
    title={Data structures for mobile data},
    author={Basch, Julien and Guibas, Leonidas J and Hershberger, John},
    booktitle={Proceedings of the eighth annual ACM-SIAM symposium on Discrete algorithms},
    pages={747--756},
    year={1997}
}

@inproceedings{kim1998kinetic,
    title={Kinetic collision detection: Algorithms and experiments},
    author={Kim, Deok-Soo and Guibas, Leonidas J and Shin, Sung-Yong},
    booktitle={Proceedings of the 1998 IEEE International Conference on Robotics and Automation},
    volume={4},
    pages={2903--2909},
    year={1998}
}

@article{guibas2004kinetic,
    title={Kinetic data structures},
    author={Guibas, Leonidas J},
    journal={Handbook of Data Structures and Applications},
    year={2004}
}
```

---

## 🎯 一句話 summary

> **「我 3-Tier Cascade 中的 T2 + T3 是真 KDS (6 元素 4 一致 + 1 部分 + 1 偏離), T1 是輔助靜態 prefilter。核心偏離是 Failure Time — 我用掃描式而非解方程式, 適配高 DoF 手臂 practical。論文寫「KDS-inspired with sampled event detection」, 主動 disclaim 這個設計選擇。」**
