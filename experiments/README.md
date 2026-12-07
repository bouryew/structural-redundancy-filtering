# `experiments/` 資料夾索引

> 這裡放所有跟「實驗」直接相關的文件。
> 工作區的總入口在上層的 [`../README.md`](../README.md)。
> Meeting 用的講稿已搬到 [`../meetings/`](../meetings/)。

---

## 📋 6 份檔案,3 種角色

### 🔥 主力檔(會反覆看的)

| 檔案 | 是什麼 | 什麼時候看 |
|---|---|---|
| **[`EXPERIMENT_LOG.md`](./EXPERIMENT_LOG.md)** | 完整實驗日誌(每個實驗的背景/指令/數字/觀察/下一步) | 想看做過什麼、最新進度 |
| **[`baseline_results.md`](./baseline_results.md)** | 4 個任務的 baseline 數字一張表 | 寫論文要複製數字、快速查 |
| **[`ADG_TECHNICAL_BRIEF.md`](./ADG_TECHNICAL_BRIEF.md)** | ADG 程式碼解讀 + 論文比對 7 個答案 + 研究空間分析 | 寫論文找技術佐證、討論方向 |

### 📖 輔助檔(偶爾看)

| 檔案 | 是什麼 | 什麼時候看 |
|---|---|---|
| [`HOW_TO_RUN.md`](./HOW_TO_RUN.md) | 跑實驗的 SOP(從 wsl 進 container 到收 log) | 第一次跑、忘記怎麼跑時 |
| [`experiment_design.md`](./experiment_design.md) | 教授給的原始任務說明書備份 | 確認原始要求(避免做錯) |

### 📁 資料夾

| 名稱 | 用途 |
|---|---|
| `logs/` | 原始 terminal log 備份(可選保留) |

### 🔗 相關但不在這裡的檔

| 在哪 | 是什麼 |
|---|---|
| [`../meetings/MEETING_TALKING_POINTS.md`](../meetings/MEETING_TALKING_POINTS.md) | Meeting 講稿(已搬到獨立資料夾) |

---

## 🔄 文件之間的關係

```
教授給原始要求
  ↓
experiment_design.md (備份)
  ↓
HOW_TO_RUN.md (怎麼執行)
  ↓
跑實驗 → terminal log → logs/
              ↓
              抓數字
              ↓
        EXPERIMENT_LOG.md ← 主要紀錄(詳細)
              +
       baseline_results.md ← 純數字表(快查)
              ↓
   寫程式碼分析 + 比對論文
              ↓
      ADG_TECHNICAL_BRIEF.md
              ↓
        ../meetings/MEETING_TALKING_POINTS.md
              ↓
     跟教授討論 → 拿到方向決策
              ↓
        (寫回 EXPERIMENT_LOG.md)
```

---

## 📊 目前實驗進度速覽

| 實驗 | 狀態 | 主要產出 |
|---|---|---|
| 0. 環境建置 | ✅ | INSTALL.md / TROUBLESHOOTING.md |
| 1. Baseline 4 任務 | ✅ | baseline_results.md |
| 2. 支援臂數調查 | ✅ | EXPERIMENT_LOG.md §2 |
| 3. Algorithm 1 定位 | ✅ | ADG_TECHNICAL_BRIEF.md |
| 3. 實作 AABB 預篩 | ⬜ | (等教授拍板再動) |

詳細紀錄請翻 [`EXPERIMENT_LOG.md`](./EXPERIMENT_LOG.md)。

---

## 💡 給未來的你 / 別人接手的指南

**如果你今天就要跟教授 meeting**:
1. 讀 [`../meetings/MEETING_TALKING_POINTS.md`](../meetings/MEETING_TALKING_POINTS.md)
2. 把 `EXPERIMENT_LOG.md` 跟 `ADG_TECHNICAL_BRIEF.md` 打開當參考

**如果你今天要繼續做實驗**:
1. 開 `EXPERIMENT_LOG.md` 看上次做到哪
2. 開 `HOW_TO_RUN.md` 複習 SOP
3. 開始跑

**如果你今天要寫碩論章節**:
1. `baseline_results.md` 找數字
2. `ADG_TECHNICAL_BRIEF.md` 找技術段落
3. `EXPERIMENT_LOG.md` 找「觀察」段落當段落素材

**如果你忘記某個實驗為什麼要做**:
1. `experiment_design.md` 看原始要求
2. `EXPERIMENT_LOG.md` 對應實驗的「對碩論的意義」段落
