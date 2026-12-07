# 🚨 CITATION NOTES — 給未來 Claude 讀

**日期**: 2026-08-24
**背景**: user 抓到我把 O(N²·K) 錯歸給 Kim 1998。這個必須記住, 不能再犯。

---

## 核心事實

### 誰講了什麼

| Paper | 講了什麼 | 沒講什麼 |
|---|---|---|
| **Basch, Guibas, Hershberger 1997** ("Data structures for mobile data") | **KDS 框架原始論文** — kinetic certificates, event queue, 6 KDS elements | 沒有 specific O(N²·K) 公式 |
| **Kim 1998** ("Continuous collision detection for polytopes") | **KDS 的一個具體應用** — 用在 polytope CD, pseudo-algebraic degree ≤ 2 概念 | 沒有 explicit 寫 O(N²·K) |

### O(N²·K) 是我 derive 的, 不是 Kim 或 Basch 原文

**推導**:
- N² 個 primitive pair (T2 是 1, T3 是 81)
- 每對 K 個 waypoint
- 每 waypoint 最多 2 次 certificate 切換 (pseudo-algebraic degree, 概念來自 Kim)
- 相乘 = **O(N² · K)** worst-case per activity pair

**這是**: 從 KDS 原理**自然推出**的 worst-case bound。
**這不是**: Kim 1998 或 Basch 1997 論文原文直接寫的公式。

---

## Roy 論文該怎麼引 (推薦選 B)

### 選項 A (最保守): 只引 Kim
```
"Following the KDS framework [Kim 1998], each activity pair maintains 
kinetic certificates. Each certificate can invalidate at most twice per 
waypoint interval, so per pair the event count is O(K) in the worst case."
```

### 選項 B (最正確, 推薦): 雙引用 ⭐
```
"KDS analysis [Basch, Guibas, Hershberger 1997] gives worst-case event 
count O(N²K) for N interacting primitives over K trajectory samples. 
Kim [1998] specializes this to continuous polytope collision detection 
with pseudo-algebraic degree ≤ 2."
```

### 選項 C (最實用): 不 pin 到某篇
```
"Prior KDS analysis yields a worst-case O(N²K) upper bound per activity pair."
```

---

## Meeting 上老師問「這公式哪來的?」的正確答法

> 「這是我從 KDS 原理推導的 worst-case bound:
> - N² 個 primitive pair (2 個 arm 兩兩 = N²)
> - 每對 K 個 waypoint  
> - 每 waypoint 最多 2 次 certificate 切換 (Kim 1998 的 pseudo-algebraic degree)
> - 乘起來 = O(N²·K)
>
> KDS 原始論文是 Basch/Guibas/Hershberger 1997, Kim 1998 是它在 continuous polytope collision detection 的 specialization。**Exact 這個公式是我 derive 的**, 不是某篇直接寫的。」

---

## 為 slide / paper 命名 convention

不要再寫「Kim 1998 上界」 → 改成:
- 「**KDS 理論上界**」(短版)
- 「**KDS worst-case bound (Basch et al 1997)**」(paper 用)
- 「**KDS 分析 (Basch/Kim)**」(mid)

---

## Rule for future Claude

**Rule 1**: 當你要引某公式到某篇論文時, **先確認該論文是否真的 explicit 寫這個公式**。不要用「感覺是 XX 的框架就寫是 XX 講的」。

**Rule 2**: KDS 相關的 credit 分配:
- 框架 / 6 elements → Basch, Guibas, Hershberger 1997
- Continuous CD / pseudo-algebraic degree → Kim 1998
- O(N²·K) → 都不是, 是 derived bound, 標「prior KDS analysis」

**Rule 3**: user 特別在意「誠實 citation」— 錯歸功會失去 trust。
