# FCL Timing Profiling — Docker 內加 timer 步驟

**目的**: 精確量化 FCL 佔 collision 總時間比例, 補完 KDS Mapping v5 P8.5 的 estimate.

**時間**: 30 分鐘 patch + 10 分鐘 rebuild + 5 分鐘/task 跑實測

---

## Step 1: 找 FCL call site (2 分鐘)

Docker 內:
```bash
cd /root/catkin_ws/src/APEX-MR
grep -n "checkCollision\|instance->checkCollision" src/adg.cpp | head -20
```

主要 call site 應該在 `findCollisionDepsTask()` 或 `findCollisionDepsTaskParallel()` 內.

---

## Step 2: 加 timer + counter (10 分鐘)

### 2.1 在 `src/adg.h` (或 adg.cpp 頂部) 加 global 變數:

```cpp
namespace tpg {
    // FCL timing stats (add near top of file)
    extern std::atomic<uint64_t> g_fcl_call_count;
    extern std::atomic<double> g_fcl_total_time_ms;
    void reset_fcl_stats();
    void print_fcl_stats(const std::string& task_name);
}
```

### 2.2 在 `src/adg.cpp` 開頭定義:

```cpp
std::atomic<uint64_t> tpg::g_fcl_call_count{0};
std::atomic<double> tpg::g_fcl_total_time_ms{0.0};

void tpg::reset_fcl_stats() {
    g_fcl_call_count = 0;
    g_fcl_total_time_ms = 0.0;
}

void tpg::print_fcl_stats(const std::string& task_name) {
    printf("[FCL_STATS] task=%s calls=%lu total_time_ms=%.2f avg_us=%.2f\n",
        task_name.c_str(),
        (unsigned long)g_fcl_call_count.load(),
        g_fcl_total_time_ms.load(),
        g_fcl_call_count.load() > 0 ? 
            (g_fcl_total_time_ms.load() * 1000.0 / g_fcl_call_count.load()) : 0.0);
}
```

### 2.3 包裝每個 `instance->checkCollision(...)` call:

**找到類似這樣的地方**:
```cpp
bool has_collision = instance->checkCollision(...);
```

**改成**:
```cpp
auto t_fcl_start = std::chrono::high_resolution_clock::now();
bool has_collision = instance->checkCollision(...);
auto t_fcl_end = std::chrono::high_resolution_clock::now();
double dt_ms = std::chrono::duration<double, std::milli>(t_fcl_end - t_fcl_start).count();
g_fcl_call_count.fetch_add(1);
double old_val = g_fcl_total_time_ms.load();
while (!g_fcl_total_time_ms.compare_exchange_weak(old_val, old_val + dt_ms));
bool has_collision_result = has_collision;
```

**可能有 2-3 個 call site 都要包**.

---

## Step 3: 在 lego_node.cpp 開始/結束時 log (5 分鐘)

**找 `src/exe/lego_node.cpp` 主流程**:

在 ADG 建構前:
```cpp
tpg::reset_fcl_stats();
```

在 ADG 建構後 (log 到 output_dir):
```cpp
tpg::print_fcl_stats(task_name);
// 或存到 CSV
std::ofstream ofs(output_dir + "/fcl_stats.csv");
ofs << "task,calls,total_ms,avg_us\n";
ofs << task_name << "," 
    << tpg::g_fcl_call_count.load() << ","
    << tpg::g_fcl_total_time_ms.load() << ","
    << (tpg::g_fcl_total_time_ms.load() * 1000.0 / tpg::g_fcl_call_count.load())
    << "\n";
```

---

## Step 4: Rebuild (5 分鐘)

Docker 內:
```bash
cd /root/catkin_ws
catkin_make -DCMAKE_BUILD_TYPE=Release --pkg apex_mr 2>&1 | tail -20
```

若編譯錯 → check 前面 patch 有無 typo.

---

## Step 5: 跑實測 (5 分鐘/task)

**Baseline (無 KDS)** — 跑 3 個代表 task:
```bash
roslaunch apex_mr lego.launch task:=cliff use_kds:=false
# 看 log 印出 [FCL_STATS] task=cliff calls=XXX total_time_ms=XXX
```

**KDS 版**:
```bash
roslaunch apex_mr lego.launch task:=cliff use_kds:=true
```

---

## Step 6: 對比表 (10 分鐘)

**得到 3 個關鍵數字**:

| Task | Baseline FCL calls | Baseline FCL time | KDS FCL calls | KDS FCL time | Wall-clock speedup |
|------|-------------------|-------------------|---------------|--------------|-------------------|
| cliff | 977K | ? ms | ? | ? ms | 3.86x |
| bridge | ? | ? ms | ? | ? ms | ? |
| rss | ? | ? ms | ? | ? ms | ? |

**算 FCL 佔比**:
```
FCL 佔比 = FCL total time / (wall-clock time)

若 FCL time = 49 sec, wall-clock = 60 sec → FCL 佔 82%
```

**驗證 story loop**:
```
Baseline: 977K calls × 50μs = 49 sec
KDS 版: 293K calls × 50μs = 14.7 sec
節省: 34.3 sec
Wall-clock 節省: baseline - baseline/3.86 = 44.4 sec
差 10 sec → KDS overhead ~10 sec (合理)
```

---

## Step 7: 更新 KDS Mapping v5 P8.5 數字

用實測數字取代 estimate:
```
【現】
FCL total time estimate: 977K × 50μs ≈ 49 秒
→ FCL 佔比 ≈ 80% (estimate)

【改】
FCL total time 實測: XX 秒 (實測 avg_us=XX)
→ FCL 佔比 = XX% (實測)
```

---

## 🎯 完成後 story 完整

- **結構冗餘 (root cause)** — P3 P4 P5 P6
- **少 FCL call (量化)** — P7 P8 (event count)
- **FCL 佔時間主導 (bridge)** — P8.5 (新加)
- **Wall-clock 加速 (so what)** — 用 3.86x

**論文 §5.6 直接抄這個 breakdown**.

---

## ⚠ 注意

1. **`use_kds` 這個 flag** 若你 launch 沒定義, 需要另外傳給 cascade filter enable/disable
2. **Baseline** 可能就是 stock APEX-MR (整個關掉 KDS)
3. **`std::atomic<double>` compare_exchange** 是 lock-free 加法, 若你的 g++ 有問題可用 `std::mutex` 保護

---

## 📅 建議時程

- **今天 (30 分鐘)**: patch + rebuild
- **明天 (30 分鐘)**: 跑 3 task, 取得數據
- **明天 (30 分鐘)**: 更新 v5 P8.5 用實測數字
- **論文寫作前**: 全 11 task 跑一次, breakdown table 進 §5.6
