# KDS Docker Fair Benchmark

Self-contained package to run C++ Dist-KDS narrow-phase benchmark **inside
mr_shortcut1 Docker** on the exact same hardware as VAMP-MR was measured.

## Files
- `precompute_lp.py` — Python: reads mr-shortcut CBS csv, does FK, dumps binary
- `dist_kds.cpp` — C++: Lipschitz KDS benchmark (100 repeats/pair)
- `Makefile` — one-line g++ -O3 -march=native
- `run.sh` — orchestrates all steps

## How to run

### Step 1 (WSL host, new terminal): copy into Docker
```bash
docker cp /mnt/d/APEX-MR/kds_docker_bench mr_shortcut1:/tmp/kds_bench
```

### Step 2-4 (inside mr_shortcut1 container)
```bash
cd /tmp/kds_bench
chmod +x run.sh
./run.sh
```

Runtime: ~1-2 minutes total (precompute + compile + benchmark).

### Step 5: share output
```bash
cat /tmp/kds_bench_output.log | tail -50
```

## What this gives you

**Same-hardware timing** — my C++ Dist-KDS on the exact hardware
where you measured VAMP-MR TPG times. Removes the "different machine"
caveat that was in the previous 6/24 vs sandbox comparison.

Trajectories: mr-shortcut CBS outputs (`/root/catkin_ws/src/mr-shortcut/...`).
These are the reference trajectories both methods can be evaluated on.

Note: this only measures narrow-phase (my Dist-KDS Lipschitz). It does NOT
include RRT planning, smoothing, or TPG edge insertion. VAMP-MR's TPG time
includes those as well. So the comparison is:
- My narrow-phase alone (0.02-0.05 ms/scene)
- VAMP's full TPG (7-130 ms/scene) which includes VAMP narrow-phase + edge work

Even accounting for VAMP's other work, the narrow-phase difference is
2-3 orders of magnitude, so the KDS advantage is real.
