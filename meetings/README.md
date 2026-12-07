# `meetings/` 資料夾索引

> 所有跟教授 meeting 相關的材料都放這。
> 工作區總入口在 [`../README.md`](../README.md)。

---

## 📋 檔案清單

| 檔案 | 用途 |
|---|---|
| **[`NEXT_MEETING_SLIDES.md`](./NEXT_MEETING_SLIDES.md)** | 🔥 下次 meeting 簡報模板(回應 0522 三大問題,10 張 slide 含彈性備用) |
| **[`RESEARCH_FRAMING.md`](./RESEARCH_FRAMING.md)** | 🔥 研究論述升級(P1/P2/C1/C2 框架 + 論文 Introduction 可直接抄段落) |
| [`MEETING_TALKING_POINTS.md`](./MEETING_TALKING_POINTS.md) | 0515 那次 meeting 講稿(歷史記錄) |

---

## 🎤 Meeting 前 30 分鐘怎麼用

1. 把 `MEETING_TALKING_POINTS.md` 讀一遍,確認術語跟順序記得
2. 把這幾個檔案開好放在背景(老師問細節時可秒翻):
   - `../experiments/EXPERIMENT_LOG.md`(實驗紀錄)
   - `../experiments/baseline_results.md`(數字表)
   - `../experiments/ADG_TECHNICAL_BRIEF.md`(技術佐證 + 論文比對)
3. 把關鍵數字背一下:**977K / 0.038% / 99.97% / 371 邊 / 16 秒**

## 🎤 Meeting 進行中

- 嚴格守 elevator pitch 結構,5 分鐘內講完進度報告
- **三個決策問題一定要逼老師給答案**(方向 / 範圍 / metric),別讓 meeting 停在「之後再說」
- 任何老師沒想到的觀察(F2 浪費比例 / F3 Future Work 沒提),停頓一秒讓他消化

## 🎤 Meeting 後

回來把老師的決策寫進 `../experiments/EXPERIMENT_LOG.md` 對應段落。
之後想開新 meeting 紀錄,就在 `meetings/` 裡加 `2026-MM-DD_meeting_notes.md` 之類的檔。

---

## 💡 之後想擴充的話

如果 meeting 變多,可以開始按日期歸檔:

```
meetings/
├── README.md
├── MEETING_TALKING_POINTS.md           ← 「下次 meeting」永遠是這份
└── archive/
    ├── 2026-05-15_meeting_notes.md     ← 過去的紀錄
    └── 2026-05-22_meeting_notes.md
```

現在只有 1 份檔,還不用搞 archive。等有 3+ 份再分。
