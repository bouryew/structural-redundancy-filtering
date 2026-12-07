# 實驗一:Baseline 數據收集結果

> 來源:`experiment_design.md` 實驗一。
> 跑通一個就填一個。每個任務同時記下 log 檔位置(在 `logs/` 下)。

---

## 收集進度

| 任務(教授名 → 實際) | 積木數 | lego_assign 跑了 | lego.launch 跑了 | 數字填完 |
|---|---|---|---|---|
| cliff | 12 | ✓ | ✓ | ✓ |
| branched_stairs → **stairs_rotated** | 14 | ✓ | ✓ | ✓ |
| bridge | 38 | ✓ | ✓ | ✓ |
| RSS → **rss** | 47 | ✓ | ✓ | ✓ |

**🎉 實驗一完成!所有 4 個任務數字已收齊。詳細分析見 [`EXPERIMENT_LOG.md`](./EXPERIMENT_LOG.md) §1.5。**

---

## 結果表格

| 任務 | 積木數 | 碰撞次數 | Type-2 邊 | TPG 建構時間 (s) | Makespan 前 (s) | Makespan 後 (s) | 改善% |
|---|---|---|---|---|---|---|---|
| cliff | 12 | 976,863 | 371 | 16.22 | 177.20 | 175.80 | 0.79% |
| stairs_rotated | 14 | 843,617 | 518 | 16.29 | 167.60 | 163.05 | **2.72%** |
| bridge | 38 | 3,012,224 | 893 | 56.67 | 560.50 | 557.25 | 0.58% |
| rss | 47 | **3,876,503** | **1,054** | **77.43** | **665.70** | **661.15** | 0.68% |

---

## 每個數字怎麼來

| 欄位 | 從 log 抓哪一行 | 哪個 launch 印的 |
|---|---|---|
| 碰撞次數 | `Adg init total XXXXXX collision checked` | `lego.launch` |
| TPG 建構時間 | `ADG initialized ... in XX.XXs` | `lego.launch` |
| Makespan 前 | `Makespan: XXX Wait Time XXX` | `lego.launch` |
| Makespan 後 | `TPG after finding shortcuts: makespan XXX s` | `lego.launch` |

> `lego_assign.launch` 主要產生任務分配檔(`*_steps.csv`),不需要從它抓數字,
> 但它**一定要先跑過**才能跑 `lego.launch`(後者要讀前者輸出的檔案)。

---

## 每個任務的 log 檔位置

跑完後 log 應該存在這:

| 任務 | log 路徑(Windows) |
|---|---|
| cliff | `D:\APEX-MR\experiments\logs\cliff.log` |
| branched_stairs | `D:\APEX-MR\experiments\logs\branched_stairs.log` |
| bridge | `D:\APEX-MR\experiments\logs\bridge.log` |
| RSS | `D:\APEX-MR\experiments\logs\RSS.log` |

(不一定每個都會存,看你想留哪些)

---

## 觀察與筆記

跑完之後在這邊寫一些觀察,例如:
- 哪些任務的 shortcut 改善幅度大?
- 碰撞次數是否跟積木數量成正比?
- 有沒有任務跑很久 / crash?
