# Q&A 記錄 · Paper Draft 討論

**用途**:
- 你 review 中文 draft (main_zh.md) 或英文 PDF (main.pdf) 過程中隨時記問題
- 我回答完後標記已解決
- 之後老師 review 或 dry run 前, 這份是「已回答問題檔」, 可以重讀

**建議寫法**:
- 直接在下面**新增 Q**, 我看到會回答 (標記為 A)
- 問題可以是: 內容 (「XX 這句想改成 YY」) / 觀念 (「什麼是 XX」) / 引用 (「這篇撐什麼」) / 結構 (「這段順序不對」) / 老師可能追問

---

## 【格式範例】

**Q1**: 這裡放你的問題
- 相關位置: 例如 §1.1 第 2 段, 或 refs.bib
- 補充: 若有 context

**A1**: 我的回答
- 標記: ⏳ 討論中 / ✅ 已解決 / 🔄 需要更多資訊 / ⚠️ 待你決定

---

## 【已回答的問題】

### Q · Kleinbort 論文對我有利嗎?
**A**: **不利**. 讀完摘要發現他們實際主張是「NN search 在某些 setting 比 CD 貴, 建議做 NN acceleration」— 引它撐「CD 是 bottleneck」等於歪讀. 已從 §1.1 拿掉, 搬到 §2.2 誠實界定. ✅

### Q · NN 是什麼?
**A**: Nearest-neighbor search (最近鄰搜尋). SBMP 每個 iteration 需要找樹裡離新抽樣點最近的 configuration. 隨樹越大越慢. Kleinbort 主張 NN search 也是 bottleneck. ✅

### Q · vamp 多機器人是哪篇?
**A**: 有**兩篇容易混淆**. Motes et al. 2026 (UIUC Parasol Lab, arXiv 2604.23960) 是**正式論文**, 是我引用「二次方 quote」的來源. VAMP-MR (Huang/Gao/Li, arXiv 2607.13478) 是**AAAI 2026 Workshop paper**, 是你**實驗 baseline**. 兩篇不同組別, 不同深度. ✅

### Q · 1.1 1.2 1.3 這些會在論文出現嗎?
**A**: **不會**. IEEE conference paper 的 Introduction 是**流暢散文**, 沒有 1.1/1.2 這種 subsection. 中文版的編號**只是給你 review 時方便定位**. §2-§6 才會有真實 subsection 編號. ✅

### Q · 我引用的論文編號都差不多, 感覺同一篇用好幾次, 這樣正常嗎?
**A**: 你的直覺對. 原本 motes2026 被引 4 次, 過度倚重. 已補 kleinbort/karaman/pan2012gpu/solovey 等新 bibkey, 分散到不同 claim. 現在 motes2026 引 4 次但每次撐不同 claim, 且不再是唯一 backbone. ✅

### Q · Introduction 費話太多嗎?
**A**: 若是 conference paper 6-8 頁, 現在 Intro 1.5-2 頁確實偏長. 但**你老師要求最少 8 頁滿頁**, 所以 Intro 這個長度**反而剛好** — 給你 buffer, 也符合 systems paper 開頭多鋪陳的慣例. **不用壓縮**. ✅

### Q · 英文版是中文版去掉小標嗎?
**A**: 不是 1:1. 英文有**合併、壓縮、footnote 化**. 例如中文 §1.6 界定範圍在英文變成 footnote, 中文 §1.3 + §1.4 在英文合併成一段, 中文的具體例子 (2→1 pair, 8→28 pair) 英文只留一句「quadratic scaling」. 我修改中文版後, **需要我做 mapping 才能同步到英文版**. ✅

---

## 【待你決定的分岔點】

**D1** · Intro §1.2 的 (ii) IL data + (iii) interactive design 沒 backing 怎麼辦?
- 選項 A: 補搜 RT-1/ALOHA/OpenVLA 撐 (ii), interactive design 找 CAD tool paper
- 選項 B: 只留 (i) digital twin, 拿掉 (ii)(iii)
- 選項 C: 保留但改 hedge 口氣 (「for example X, and other emerging workflows」)
- ⏸ 待你決定

**D2** · Motes 2026 標籤方式?
- 現在寫「Motes, Morales, Amato 2026 (VAMP 多機器人延伸)」— 可能跟 VAMP-MR 混淆
- 建議改成「Motes et al. 2026 (Multi-Robot Motions in Milliseconds, UIUC 團隊)」
- ⏸ 待你決定

**D3** · 下一個先寫哪節?
- 建議 §4 Experiments (材料齊全, 最快產出)
- 或 §3 Method (你熟, 技術核心)
- 或 §2 Related Work (引用整理 + Kleinbort 誠實界定)
- ⏸ 待你決定

---

## 【新問題區 · 你直接在這裡加】

**Q**:

**Q**:

**Q**:

**Q**:

**Q**:
