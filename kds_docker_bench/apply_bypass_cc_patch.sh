#!/bin/bash
# Patch tpg.cpp so that when VAMP_NO_CC=1, checkCollision is bypassed
# (returns false immediately). This lets us measure pure TPG_overhead
# (edge insertion + cycle check + graph management, no narrow-phase).
#
# Usage:
#   bash apply_bypass_cc_patch.sh
#   cd /root/vamp-mr/mr_planner_core/build && make -j4 && cp mr_planner_core_plan /usr/local/bin/
#   VAMP_NO_CC=1 python3 /tmp/fair_benchmark_v2.py

set -e

TPG_CPP="/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"

echo "=== Applying bypass patch to $TPG_CPP ==="

python3 <<'PYEOF'
import re
path = "/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
with open(path) as f:
    src = f.read()

# Patch 1: single checkCollision wrap — replace instance->checkCollision(...)
# with (getenv("VAMP_NO_CC") ? false : instance->checkCollision(...))
# BUT: my earlier patch already wraps it, need to modify the wrapped version
# Look for pattern: bool _coll = instance->checkCollision({node_i->pose, node_j->pose}, true);
p1 = r'bool _coll = instance->checkCollision\(\{node_i->pose, node_j->pose\}, true\);'
r1 = 'bool _coll = std::getenv("VAMP_NO_CC") ? false : instance->checkCollision({node_i->pose, node_j->pose}, true);'
src, n1 = re.subn(p1, r1, src, count=1)
print(f"Patched single checkCollision wrap: {n1}")

# Patch 2: parallel checkCollision - modify inside the omp block
p2 = r'collision_results\[idx\] = instance->checkCollision\(\s*\{node_i->pose, check_nodes\[idx\]->pose\}, true\);'
r2 = 'collision_results[idx] = std::getenv("VAMP_NO_CC") ? false : instance->checkCollision({node_i->pose, check_nodes[idx]->pose}, true);'
src, n2 = re.subn(p2, r2, src, count=1)
print(f"Patched parallel checkCollision: {n2}")

# Make sure <cstdlib> is included for getenv
if '#include <cstdlib>' not in src:
    # add near the top after other includes
    src = re.sub(r'(#include <chrono>)', r'\1\n#include <cstdlib>', src, count=1)
    print("Added #include <cstdlib>")
else:
    print("cstdlib already included")

with open(path, 'w') as f:
    f.write(src)
print(f"Wrote {path}")
PYEOF

echo ""
echo "=== Verify ==="
grep -n "VAMP_NO_CC" "$TPG_CPP" | head
echo ""
echo "=== NOW REBUILD ==="
echo "  cd /root/vamp-mr/mr_planner_core/build"
echo "  touch /root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
echo "  make mr_planner_core_plan 2>&1 | tail -10"
echo "  cp mr_planner_core_plan /usr/local/bin/"
echo ""
echo "=== THEN RUN BENCHMARK WITH VAMP_NO_CC=1 (measures pure TPG_overhead) ==="
echo "  VAMP_NO_CC=1 python3 /tmp/fair_benchmark_v2.py 2>&1 | tee /tmp/fair_no_cc.log"
