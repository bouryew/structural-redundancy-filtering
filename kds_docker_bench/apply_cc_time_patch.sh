#!/bin/bash
# Patch VAMP-MR tpg.cpp/tpg.h to track and log col_check time separately.
# Usage: bash apply_cc_time_patch.sh
#
# Adds t_cc_pre_ member and instruments the 2 hot checkCollision call sites
# in tpg.cpp (line 518 single and line 629 parallel).

set -e

VAMP_ROOT="/root/vamp-mr/mr_planner_core"
TPG_H="$VAMP_ROOT/include/mr_planner/execution/tpg.h"
TPG_CPP="$VAMP_ROOT/src/execution/tpg.cpp"

echo "=== Backing up originals ==="
cp "$TPG_H" "$TPG_H.bak"
cp "$TPG_CPP" "$TPG_CPP.bak"

echo "=== Patch 1: Add t_cc_pre_ member in tpg.h ==="
# After "int num_colcheck_pre_ = 0;" add "double t_cc_pre_ = 0.0;"
sed -i '/int num_colcheck_pre_ = 0;/a\        double t_cc_pre_ = 0.0;' "$TPG_H"
grep -A 1 "num_colcheck_pre_" "$TPG_H" | head -5

echo ""
echo "=== Patch 2: Reset t_cc_pre_ in tpg.cpp init (line ~386) ==="
# After "num_colcheck_pre_ = 0;" add "t_cc_pre_ = 0.0;"
sed -i '/num_colcheck_pre_ = 0;/a\    t_cc_pre_ = 0.0;' "$TPG_CPP"
grep -A 1 "num_colcheck_pre_ = 0;" "$TPG_CPP" | head -5

echo ""
echo "=== Patch 3: Wrap single checkCollision (~line 518) ==="
# Match: "                    if (instance->checkCollision({node_i->pose, node_j->pose}, true)) {"
# Replace with timing wrapper
python3 <<'PYEOF'
import re
path = "/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
with open(path) as f:
    src = f.read()

pattern = r'(\s+)if \(instance->checkCollision\(\{node_i->pose, node_j->pose\}, true\)\) \{'
replacement = (
    r'\1auto cc_start = std::chrono::high_resolution_clock::now();\n'
    r'\1bool _coll = instance->checkCollision({node_i->pose, node_j->pose}, true);\n'
    r'\1t_cc_pre_ += std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::high_resolution_clock::now() - cc_start).count() * 1e-9;\n'
    r'\1if (_coll) {'
)
new_src, n = re.subn(pattern, replacement, src, count=1)
if n == 0:
    print("  WARN: single checkCollision pattern not found in expected form")
else:
    print(f"  Patched {n} single checkCollision site")
    with open(path, 'w') as f:
        f.write(new_src)
PYEOF

echo ""
echo "=== Patch 4: Wrap parallel checkCollision (~line 629) ==="
python3 <<'PYEOF'
import re
path = "/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
with open(path) as f:
    src = f.read()

# Match block: std::vector<bool> collision_results(...); #pragma omp ... for ... instance->checkCollision(...); }
pattern = r'(\s+)std::vector<bool> collision_results\(check_nodes\.size\(\), false\);\n(\s+)#pragma omp parallel for if\(check_nodes\.size\(\) > 10\)\n(\s+)for \(int idx = 0; idx < check_nodes\.size\(\); idx\+\+\) \{\n(\s+)collision_results\[idx\] = instance->checkCollision\(\n(\s+)\{node_i->pose, check_nodes\[idx\]->pose\}, true\);\n(\s+)\}'

replacement = (
    r'\1std::vector<bool> collision_results(check_nodes.size(), false);\n'
    r'\2auto cc_par_start = std::chrono::high_resolution_clock::now();\n'
    r'\2#pragma omp parallel for if(check_nodes.size() > 10)\n'
    r'\3for (int idx = 0; idx < check_nodes.size(); idx++) {\n'
    r'\4collision_results[idx] = instance->checkCollision(\n'
    r'\5{node_i->pose, check_nodes[idx]->pose}, true);\n'
    r'\6}\n'
    r'\2t_cc_pre_ += std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::high_resolution_clock::now() - cc_par_start).count() * 1e-9;'
)
new_src, n = re.subn(pattern, replacement, src, count=1)
if n == 0:
    print("  WARN: parallel checkCollision pattern not found in expected form")
else:
    print(f"  Patched {n} parallel checkCollision site")
    with open(path, 'w') as f:
        f.write(new_src)
PYEOF

echo ""
echo "=== Patch 5: Add cc_time to log line 499 ==="
# Find the log("in ..." + " col checks" line and add another log after it
python3 <<'PYEOF'
path = "/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
with open(path) as f:
    src = f.read()

old = 'log("in " + std::to_string(t_init_ + t_simplify_) + " s, " + std::to_string(num_colcheck_pre_) + " col checks", LogLevel::HLINFO);'
new = old + '\n    log("cc_time: " + std::to_string(t_cc_pre_ * 1000.0) + " ms (narrow-phase only)", LogLevel::HLINFO);'
new_src = src.replace(old, new, 1)
if src == new_src:
    print("  WARN: log line not found in expected form")
else:
    print("  Patched log line")
    with open(path, 'w') as f:
        f.write(new_src)
PYEOF

echo ""
echo "=== Verify patches ==="
echo "-- tpg.h has t_cc_pre_ --"
grep "t_cc_pre_" "$TPG_H" | head
echo "-- tpg.cpp has t_cc_pre_ tracking --"
grep -c "t_cc_pre_" "$TPG_CPP"
grep "cc_time" "$TPG_CPP" | head

echo ""
echo "=== ALL PATCHES APPLIED ==="
echo "If any WARN above, check manually. Then:"
echo "  cd $VAMP_ROOT/build"
echo "  make -j4"
echo "  cp mr_planner_core/apps/mr_planner_core_plan /usr/local/bin/"
