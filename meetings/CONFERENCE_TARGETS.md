# 投稿場域整合清單(2026-06-08 v2,Claude + Perplexity 交叉比對)

> **重要警告**: 所有 deadline 都要去**官網最後確認**才動筆。
> Conference deadline 經常 extend,本清單是 narrow down 用,不是權威時程表。
>
> **資料來源**: Claude WebSearch(IEEE 官網) + Perplexity 整理 + 交叉比對。
> 兩份一致的部分標 ✅,有差異的標 ⚠️ 並註明。

> **研究方向關鍵字**: multi-robot motion planning, multi-arm manipulation,
> TPG (Temporal Plan Graph), broad-phase collision detection, AABB,
> critical path analysis, trajectory shortcutting, cooperative assembly

---

## ⭐ 三層投稿時程(直接報告給老師用)

| 層級 | 場域 | 截稿 | 行動時機 | 對應你的進度 |
|---|---|---|---|---|
| **L1 保底** | **CACS 2026**(台灣,IEEE Xplore) | **2026/8/15** ✅ | 立刻開始寫 | 方向 B + sensitivity 就夠 |
| **L1 保底** | **NCAR 2026**(台灣) | 主辦公告 | 立刻查 | 同上 |
| **L2 主目標** | **RA-L**(IEEE 期刊,rolling) | 隨時 ✅ | B+C 完成後 | 兩個方向都做完再投 |
| **L3 挑戰** | **ICRA 2027** | 約 2026/9(待公告) | 2026 年底前準備 | B+C+多臂驗證 |
| **L4 超目標** | **RSS 2027 / T-RO** | 2027/1 / rolling | 碩論末期 | 完整方法論+多 framework |

---

## 1. 國際旗艦會議

### 1.1 ICRA 2027 ⭐⭐⭐⭐⭐

| 項目 | 內容 |
|---|---|
| **截稿** | ⚠️ **約 2026/9 待公告**(ICRA 2026 已過,2027 未公布) |
| 會期 | 2027 年某城市 |
| 頁數 | 6+2(可選 RA-L 投稿模式) |
| 接受率 | ~38-45% |
| 適合度 | ⭐⭐⭐⭐⭐(完全 fit) |
| Workshop | ✅ 有 |
| 官網 | https://2027.ieee-icra.org/contribute/ |

**為什麼適合你**: 機器人最大會議,multi-robot planning / manipulation / motion planning 都是核心 track。你的 AABB pre-filter + shortcutting 是典型 robotics systems contribution。

### 1.2 IROS 2026 ⭐⭐⭐⭐⭐ ❌ 已過

| 項目 | 內容 |
|---|---|
| **截稿** | ❌ **2026/3/2 已過** |
| 會期 | 2026/9/27-10/1 Pittsburgh, USA |
| IROS 2027 | 預估 2027/3 截稿 |

**為什麼相關**: 對 system motion planning paper 友善,你的量化成果(collision-check reduction)符合 IROS 偏好。**目標改投 IROS 2027**。

### 1.3 RSS 2027 ⭐⭐⭐⭐ 高端會議

| 項目 | 內容 |
|---|---|
| **截稿** | 約 2027/1 底(RSS 2026 2026/1/30 已過) |
| 會期 | 2027 某城市 |
| 頁數 | 8 頁 |
| 接受率 | ~25-30%(難) |
| 適合度 | ⭐⭐⭐⭐ |

**為什麼適合**: 算法新意 + 理論味道。APEX-MR 就是 RSS 2025。
**門檻**: 較高,你需要把方法從「實驗 paper」升級成「有理論一般化的 framework」。

### 1.4 CoRL 2026 ⭐⭐ ❌ 已過

| 項目 | 內容 |
|---|---|
| **截稿** | ❌ **2026/5/29 已過** |
| 會期 | 2026/11/9-12 Austin, TX |
| 適合度 | ⭐⭐(偏 learning,你方法不靠 ML) |

**為什麼不太 fit**: CoRL 偏 robot learning,你的方法是 algorithmic。
**例外**: 如果你的 workshop 投稿想 carve out 一個 "learning-aware planning" 角度可投。

---

## 2. IEEE 期刊(最推薦的主目標)

### 2.1 RA-L ⭐⭐⭐⭐⭐ **首選**

| 項目 | 內容 |
|---|---|
| **截稿** | ✅ **rolling submission(隨時投)** |
| 頁數 | 8 頁(短文) |
| 審稿時程 | 約 6 個月決定,平均 4 個月見刊 |
| 接受率 | 競爭強(類似 ICRA 等級) |
| 適合度 | ⭐⭐⭐⭐⭐ |
| **附加福利** | ✅ 接受後可選擇在 ICRA / IROS 報告 |
| 官網 | https://www.ieee-ras.org/publications/ra-l/ |

**為什麼 RA-L 是首選**:
- ✅ 沒 deadline 壓力,B+C 寫完即投
- ✅ 8 頁好寫(比 ICRA 6 頁長,但比期刊短)
- ✅ 期刊頭銜對申請博士、找工作都加分
- ✅ 接受後還能在會議報告 = **一稿兩用**

### 2.2 T-RO(IEEE Transactions on Robotics)⭐⭐⭐⭐

| 項目 | 內容 |
|---|---|
| **截稿** | rolling |
| 頁數 | 長文 |
| 審稿時程 | 6-12 個月 |
| 適合度 | ⭐⭐⭐⭐ |

**何時投**: 把成果整理成完整理論 + 多 framework 驗證的版本。**碩論寫完再考慮**,不是首篇。

### 2.3 IJRR ⭐⭐⭐⭐

| 項目 | 內容 |
|---|---|
| **截稿** | rolling |
| 頁數 | 長文(20-30 頁) |
| 審稿時程 | 6-12 個月 |
| 適合度 | ⭐⭐⭐⭐(但要 full study) |

**何時投**: 把方法包裝成「通用加速 framework」。**博士等級工作**,碩士可放未來目標。

---

## 3. 中型會議(備案)

### 3.1 CASE 2026

| 項目 | 內容 |
|---|---|
| 截稿 | ❌ 2026 已過(2027 約 2027/4) |
| 會期 | 2026/8/17-21 Shenyang, China |
| 接受率 | ~50% |
| 適合度 | ⭐⭐⭐(自動化、組裝直接 fit) |

### 3.2 AIM 2026

| 項目 | 內容 |
|---|---|
| 截稿 | ❌ 主會 2026/6/10 已過 |
| **LBR** | ⚠️ Late Breaking Results 可能還可投,需 check |
| 會期 | 2026/7/7-10 Genova, Italy |

### 3.3 AAMAS / HRI ⭐⭐ 不推薦

兩份都評 2 分,**不太 fit**。AAMAS 偏 multi-agent coordination 理論,HRI 偏人機互動。你的方法不主打這兩塊。

---

## 4. 台灣本土場域(保底 + 第一篇練手)

### 4.1 CACS 2026 ⭐⭐⭐⭐ **強烈推薦保底**

| 項目 | 內容 |
|---|---|
| **截稿** | ✅ **2026/8/15** |
| 會期 | 2026/10/21-24 逢甲大學,台中 |
| 頁數 | 通常 4-6 頁 |
| **IEEE Xplore 收錄** | ✅ 是 |
| 適合度 | ⭐⭐⭐(robotics, automation, AI session 都有) |
| 官網 | https://cacs2026.fcu.edu.tw/ |

**為什麼是最強保底**:
- ✅ deadline 還有 2 個月,進度夠投
- ✅ IEEE Xplore 收錄 = 比純台灣本地會議國際能見度高
- ✅ 國內審稿壓力小於 ICRA
- ✅ 適合當「碩論首篇 paper」練手

### 4.2 NCAR 2026 / ARIS 2026 ⭐⭐⭐

| 項目 | 內容 |
|---|---|
| **舉辦** | ⚠️ 2026/8/24-26(可能在台灣) |
| 截稿 | 待主辦公告,可能 7 月底前 |
| 適合度 | ⭐⭐⭐(台灣機器人圈第一次曝光) |

**為什麼考慮**: 台灣本地機器人圈聚會,適合認識國內機器人研究者、口試前曝光。
**注意**: 比 CACS 更 niche,IEEE Xplore 收錄狀況需 check。

### 4.3 其他國內小型研討會

| 場域 | 評估 |
|---|---|
| 2026 人工智慧與資訊系統研討會 | ⭐⭐(AI 為主,robotics 算 sub-track) |
| 產品創新與 AI 科技輔具設計研討會 | ⭐⭐(輔具導向,你的方法可硬扣但不自然) |
| 智慧自動化研討活動 | ⭐⭐(多為交流性質,publication 不見得有 IEEE Xplore) |

**建議**: 跳過,集中火力投 CACS 跟 NCAR。

---

## 5. Workshop(輕鬆投稿,適合首次)

### 5.1 ICRA 2027 / IROS 2027 Workshops

- 預估 2026/12-2027/2 開放投稿
- 頁數 2-4 頁 extended abstract
- 接受率高,適合首篇

**候選 workshop**(看 2026 例子):
- TC Algorithms for Planning & Control of Robot Motion ★ **超 fit**
- Multi-Robot Systems Workshop
- Task and Motion Planning Workshop

### 5.2 為什麼考慮 Workshop

- ✅ 投稿壓力低,審稿過率高
- ✅ 證明研究方向有人關注
- ⚠️ **大多 workshop 不算正式 publication**(只是 extended abstract)
   → 你可以**同樣內容再擴寫投正會**,不算 self-plagiarism
- ✅ 適合「碩論寫完前的暖身」

---

## 6. 老師可能問的問題 + 答案

### Q1. 為什麼不投 ICRA 2026 或 IROS 2026?
**A**: 兩個都已過 deadline(ICRA 2026 約 2025/9 截稿,IROS 2026 2026/3/2)。目標改投 ICRA 2027 或 IROS 2027。

### Q2. 為什麼推 CACS 不推直接挑 ICRA?
**A**: CACS deadline 8/15 跟我的進度匹配(B 已完成 + sensitivity);ICRA 2027 截稿要等到 2026/9,中間 1.5 個月空檔可拿來做 C + 多臂擴展。**兩者不衝突,可以同時**。

### Q3. RA-L 跟 ICRA 差別?
**A**:
- RA-L = 期刊頭銜,rolling 不用等,8 頁
- ICRA = 會議,9 月截稿,6 頁
- **RA-L 接受後可去 ICRA 報告 = 一稿兩用**,所以投 RA-L > 投 ICRA(對碩論)

### Q4. 為什麼不投 CoRL?
**A**: CoRL 偏 learning-based,你方法是 algorithmic(broad-phase pruning + critical path)不靠 ML。**不勉強投 CoRL,除非加 learning 元素**。

### Q5. 為什麼不投 RSS?
**A**: RSS 接受率 ~25-30%,且重視理論一般化。**目標 RSS 2027**,但要先把方法升級成「有 theory 的 framework」才有機會,目前不是首選。

---

## 7. 我的最終建議(報告給老師)

> **三層投稿策略**:
>
> **第一階段(2026/8/15 前)**:投 **CACS 2026**(逢甲大學,IEEE Xplore 收錄)。
> 用方向 B + sensitivity analysis 寫成 6 頁短文。**這是保底,確保碩論有 publication**。
>
> **第二階段(2026/9-12)**:把方向 C 做完 + 多臂擴展,寫成 8 頁投 **RA-L**(rolling)。
> RA-L 接受後可去 ICRA / IROS 報告,**一稿兩用**。
>
> **第三階段(2027 上半年)**:看 RA-L 進度,評估要不要把完整版本擴寫投 **T-RO** 或 **RSS 2027**。
>
> **老師,這個三層策略您同意嗎?還是您建議跳過 CACS 直接挑戰 ICRA 2027?**

---

## 8. 兩份資料差異速查表

| 項目 | Claude 版 | Perplexity 版 | 結論 |
|---|---|---|---|
| ICRA 焦點 | 2027 | 2026(已過) | 用 2027 |
| 台灣場域 | CACS | NCAR + ARIS | 都列,以 CACS 為首選 |
| AAMAS/HRI | 沒提 | 評 2 分不推 | 跳過 |
| RA-L 福利 | 強調可去 ICRA 報告 | 沒提 | 採用 Claude |
| CoRL workshop | 沒提 | 提 learning-aware 切入 | 列為備案 |

---

## 9. 投稿前 checklist

對每個目標場域,投稿前確認:

- [ ] 官網最新 deadline(自己再 check 一次)
- [ ] paper template(LaTeX / Word)下載
- [ ] 頁數限制(含 / 不含 references)
- [ ] 是否需要 video / supplementary
- [ ] anonymized review 還是 single-blind
- [ ] 有沒有 area / track 要選
- [ ] 投稿系統帳號(PaperPlaza / OpenReview / Manuscript Central)

---

## 修訂歷史

| 日期 | 變更 |
|---|---|
| 2026-06-08 v1 | 初版(Claude WebSearch) |
| 2026-06-08 v2 | 整合 Perplexity 結果,加 NCAR/ARIS/AAMAS/HRI 評估,加 Q&A 預備 |

---

## Sources

- [IEEE ICRA 2027](https://2027.ieee-icra.org/contribute/)
- [IROS 2026 Important Dates](https://2026.ieee-iros.org/about/important-dates/)
- [RA-L Publications](https://www.ieee-ras.org/publications/ra-l/)
- [RSS Call for Papers](https://roboticsconference.org/information/cfp/)
- [CoRL 2026 CFP](https://www.corl.org/contributions/call-for-papers)
- [AIM 2026](https://aim2026.com/)
- [CASE 2026](https://2026.ieeecase.org/)
- [CACS 2026 逢甲大學](https://cacs2026.fcu.edu.tw/)
- [IJRR SAGE](https://journals.sagepub.com/home/ijr)
- Perplexity 整理(NCAR / ARIS / AAMAS / HRI 來源)
