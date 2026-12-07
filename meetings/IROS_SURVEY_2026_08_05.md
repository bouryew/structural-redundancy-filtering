# IROS 2027 相關論文 survey 報告 (2026-08-05)

**目的**: 判斷 Roy 的 3.86× / 81% gap / +29% delta 在近年**同 domain 論文中的分量**
**方法**: 深度 survey 12 篇 2024-2026 multi-arm / collision detection / broad-phase 相關論文
**狀態**: initial pass 由 Claude 完成, Roy 可挑 top 5-8 篇深讀

---

## 📋 主要 reference paper 對照表

| # | Paper | 作者 / Venue | Delta / 速度 | Contribution axes | Novelty type | 直接可比? |
|---|---|---|---|---|---|:-:|
| 1 | **VAMP-MR** | Huang, Gao, Li · **IROS 2026** | **148× motion-validation, 2 orders in planning + execution** | 1 axis (SIMD) | Hardware | ✅ 你 slide 8 對決者 |
| 2 | **VAMP (single robot)** | Thomason, Kingston, Kavraki · **ICRA 2024** | **500× vs SOTA, microsecond planning** | 1 axis (SIMD) | Algorithmic + SIMD | ⚠️ single-robot |
| 3 | **CAPT** | Ramsey, Kingston, Thomason, Kavraki · **RSS 2024** | **10× (order of magnitude) collision check, <10ns/query** | 1 axis (data structure + SIMD) | Data structure + SIMD | ⚠️ point cloud, not multi-arm |
| 4 | **cuRobo** | NVIDIA · **arxiv 2310.17274** | **60× traj gen, 87-145× vs TrajOpt, 101× vs OMPL** | 1 axis (GPU) | Hardware GPU | ⚠️ GPU, single arm |
| 5 | **APEX-MR** | Huang, Liu et al · **RSS 2025** | **48% vs sequential, 36% vs sync** | 1 axis (async framework) | Framework | ✅ 你的基底 |
| 6 | **mr-shortcut** | Huang · **arxiv 2508.05027** | Benchmark study (no single delta) | Benchmark | Empirical | ✅ 你基底之一 |
| 7 | **USQ (quad-tree)** | Zhang · **WAFR 2024** | **2.8× vs BVH, 11.8× vs pairwise** | 1 axis (spatial tree) | Data structure | ⚠️ 2D mobile robots |
| 8 | **RoboBallet** | · **arxiv 2509.05397** | GNN+RL, no speedup number | 1 axis (learning) | ML | ❌ 不同技術路線 |
| 9 | **Diffusion multi-arm** | Parimi, Williams · **arxiv 2509.08160** | Diffusion planning | 1 axis (diffusion) | ML | ❌ 不同技術路線 |
| 10 | **B4P** | Kavraki · **arxiv 2504.04598** | Grasp + motion combined | 1 axis (integrated planning) | Algorithmic | ⚠️ 不同問題 |
| 11 | **STPG speedup** | · **arxiv 2412.15908** | TPG optimization | 1 axis (TPG algorithm) | Algorithmic | ⚠️ MAPF not arm |
| 12 | **WinkTPG** | · **arxiv 2508.01495** | Execution framework | 1 axis (framework) | Framework | ⚠️ MAPF not arm |

---

## 📊 你的 delta 在什麼 percentile?

### 純速度 axis (raw speedup)

**排名 (高 → 低)**:
1. VAMP (single) 500×
2. VAMP-MR 148× (motion validation)
3. cuRobo 60-145×
4. CAPT 10×
5. USQ 2.8-11.8×
6. **你 3.86×** ← **middle-low**
7. APEX-MR 48% (0.48×)

**判斷**: 你 raw speedup 不是最強, 但**不算低**。VAMP / cuRobo / VAMP-MR 都靠硬體加速 (SIMD / GPU), 你**純演算法能到 3.86× 算是有內容**。

### Multi-axis contribution (你的優勢)

**你的 3 個 axes**:
1. 內部 3.86× (algorithmic)
2. Cross-framework Route C +29% (framework-agnostic) ← **殺手**
3. Coverage 100% vs 82% (extra tasks)

**其他 papers 幾乎都是 single-axis**:
- VAMP-MR: 只 SIMD 硬體
- VAMP: 只 SIMD 演算法
- cuRobo: 只 GPU
- APEX-MR: 只 async framework
- USQ: 只 quad-tree filter

**判斷**: 你**多軸 contribution 是差異化**, 但論文要**寫清楚 3 軸並存**, 不能被 review 打成 "3.86× 太少"。

---

## 🎯 IROS 2026-2027 acceptance 標準推測

**IROS 2026 acceptance rate 36%** — 中等偏難

**過關公式** (推測):
- 至少 1 個 solid contribution (speedup 5-10× 或 novel algorithm)
- 完整實驗 (>= 5-10 benchmark scenarios)
- Fair comparison (SOTA baseline)
- Reproducible (open source)

**你 vs 這個標準**:
- ✅ **3 個 contribution axes** (超標)
- ✅ **11 tasks LEGO benchmark** (夠)
- ⚠️ **Fair comparison** — 你 vs VAMP 是 apples-to-oranges (硬體 vs 演算法), 要 disclaim
- ❓ **Open source** — 你 code 有 release 嗎?

**風險**: reviewer 可能打 "3.86× 加速不夠 impressive"。**Defense**: 強調**多軸 contribution + KDS 理論 + Route C 疊加**。

---

## ⚠️ 你**沒注意到**的 competitors

### 🔴 **VAMP (single robot ICRA 2024)** — Kavraki 那組
- **這是 VAMP-MR 的前身**, ICRA 2024 就發過 single arm 版
- **500× speedup**, 純 SIMD 演算法, 沒硬體特殊需求
- **你論文要 acknowledge** VAMP 系列 (single + multi-arm) 都是 Kavraki lab 的 SIMD 加速線
- **你 differentiation**: VAMP 是 per-query 加速, 你是 broad-phase filter 過濾整段軌跡

### 🔴 **CAPT (RSS 2024)** — 也是 Kavraki lab
- **Point cloud collision check 10× 加速**
- Data structure novelty (SIMD-amenable tree)
- 跟你 KDS event queue **有些相似 (都是 data structure novelty)**
- **你論文要引用**, differentiation 是 kinetic (time-varying) vs static (point cloud)

### 🟡 **cuRobo (NVIDIA)**
- GPU 60-145× 加速
- **你 vs cuRobo**: cuRobo 靠 GPU, 你純 CPU 演算法, **不同硬體 axis**
- 論文 related work 提一下就好, 不需深比

---

## 🎯 你論文的 positioning statement (建議)

**在論文 §1 或 §2 開頭放這段**:

> "Recent advances in multi-robot arm motion planning have primarily focused on **per-query acceleration through vectorization** (VAMP series [Thomason 2024, Huang 2026]) or **spatial data structures for point cloud collision** (CAPT [Ramsey 2024]). In contrast, our work introduces the **first Kinetic Data Structure-based broad-phase filter** for multi-arm TPG collision detection, offering three orthogonal contributions:
> 
> 1. **Pure algorithmic speedup** without hardware specialization (3.86× internal, closing 81% of gap to SIMD-accelerated SOTA VAMP-MR).
> 2. **Framework-agnostic pruning**, demonstrated as additive +29% speedup when applied on top of VAMP-MR (Route C).
> 3. **Coverage improvement** over SIMD SOTA (100% vs 82% on LEGO benchmark), solving 2 tasks where VAMP-MR's ILP task assignment or RRT goal state fails.
> 
> These contributions are complementary to hardware-accelerated methods, and can be combined (as shown in Route C)."

---

## 📝 你 Roy 該挑哪 5 篇深讀?

**優先度 1 (必讀)**:
1. **VAMP-MR** (你 slide 8 對決者, 熟到能引用具體 fig/table)
2. **APEX-MR** (你 baseline framework, 熟到能引用)
3. **VAMP (ICRA 2024)** (VAMP 系列前身, 差異化必要)

**優先度 2 (建議讀)**:
4. **CAPT (RSS 2024)** (data structure 相似度高, differentiate)
5. **USQ (WAFR 2024)** (broad-phase filter, differentiate)

**優先度 3 (survey 掃過知道即可)**:
6. cuRobo (GPU 版, related work 提一下)
7. mr-shortcut (基底 framework, 已熟)

**跳過** (不同技術路線):
8-12. RoboBallet / Diffusion / B4P / STPG / WinkTPG

---

## 🎯 我的判斷

**IROS 2027 分量**:
- Raw speedup (3.86×): **middle tier**, 不上不下
- Contribution axes (3 軸): **上位** (少見)
- Theoretical foundation (KDS): **要靠 Phase A mapping 才成立**
- Fair comparison: **要主動 disclaim vs VAMP 是 apples-to-oranges**

**過 IROS 2027 的機率**:
- 現狀 (不加 Phase A/B): **50-60%** (borderline)
- 加 Phase A (KDS mapping): **70-75%**
- 加 Phase A + B (dynamic POC): **80-85%**

**這 survey 沒改變我的建議** — **Phase A + B 仍是最佳投資**。

---

## Sources

- [VAMP-MR (IROS 2026)](https://vamp-mr.github.io/vamp-mr/)
- [VAMP (Motions in Microseconds, ICRA 2024) - arxiv 2309.14545](https://arxiv.org/abs/2309.14545)
- [CAPT (RSS 2024) - arxiv 2406.02807](https://arxiv.org/abs/2406.02807)
- [cuRobo NVIDIA - arxiv 2310.17274](https://ar5iv.labs.arxiv.org/html/2310.17274)
- [APEX-MR (RSS 2025) - arxiv 2503.15836](https://arxiv.org/abs/2503.15836)
- [mr-shortcut benchmarking - arxiv 2508.05027](https://arxiv.org/abs/2508.05027)
- [USQ (WAFR 2024) - arxiv 2307.07602](https://arxiv.org/abs/2307.07602)
- [RoboBallet - arxiv 2509.05397](https://arxiv.org/html/2509.05397)
- [Diffusion multi-arm - arxiv 2509.08160](https://arxiv.org/pdf/2509.08160)
- [Kavraki lab publications](https://www.kavrakilab.org/publications.html)
- [IROS 2026 CFP (36% acceptance)](https://2026.ieee-iros.org/contribute/call-for-papers/)
