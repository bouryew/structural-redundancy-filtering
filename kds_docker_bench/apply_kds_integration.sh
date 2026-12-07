#!/bin/bash
# Integrate KDS narrow-phase into VAMP-MR tpg.cpp findCollisionDepsParallel.
# When KDS_ENABLED=1 and VAMP_KDS_ENV=<env> are set, uses precomputed
# KDS collision cache instead of instance->checkCollision.
#
# Usage:
#   bash apply_kds_integration.sh
#   cd /root/vamp-mr/mr_planner_core/build
#   touch /root/vamp-mr/mr_planner_core/src/execution/tpg.cpp
#   make mr_planner_core_plan -j4
#   cp mr_planner_core_plan /usr/local/bin/
#
# Then run with:
#   KDS_ENABLED=1 VAMP_KDS_ENV=panda_two mr_planner_core_plan ...

set -e

VAMP_CORE="/root/vamp-mr/mr_planner_core"
TPG_CPP="$VAMP_CORE/src/execution/tpg.cpp"
HEADER_DEST="$VAMP_CORE/include/mr_planner/execution/kds_narrow_phase.hpp"

echo "=== 1. Copy kds_narrow_phase.hpp into VAMP-MR include ==="
cp /tmp/kds_bench/kds_narrow_phase.hpp "$HEADER_DEST"
echo "  Copied to $HEADER_DEST"

echo ""
echo "=== 2. Add #include at top of tpg.cpp (after existing includes) ==="
if ! grep -q "kds_narrow_phase.hpp" "$TPG_CPP"; then
    python3 <<'PYEOF'
import re
path = "/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
with open(path) as f:
    src = f.read()
# Insert include after the first block of #include lines
# Find #include <cstdlib> (added earlier) and add after
if '#include <cstdlib>' in src:
    src = src.replace('#include <cstdlib>',
                       '#include <cstdlib>\n#include "mr_planner/execution/kds_narrow_phase.hpp"', 1)
else:
    # Fallback: add near first #include
    src = re.sub(r'(#include <chrono>)',
                 r'\1\n#include "mr_planner/execution/kds_narrow_phase.hpp"',
                 src, count=1)
with open(path, 'w') as f:
    f.write(src)
print("  Added #include \"mr_planner/execution/kds_narrow_phase.hpp\"")
PYEOF
else
    echo "  Already included, skipping"
fi

echo ""
echo "=== 3. Patch findCollisionDepsParallel: precompute + query ==="
python3 <<'PYEOF'
import re
path = "/root/vamp-mr/mr_planner_core/src/execution/tpg.cpp"
with open(path) as f:
    src = f.read()

# 3a. Insert KDSCache precompute right after "bool TPG::findCollisionDepsParallel(...)" opening brace
# The signature spans multiple lines, so find opening of function body
sig = "bool TPG::findCollisionDepsParallel(std::shared_ptr<PlanInstance> instance, const MRTrajectory &solution,\n    const TPGConfig &config) {"
if sig in src:
    inject_after_sig = sig + """
    // === KDS integration (via KDS_ENABLED=1 env var) ===
    std::unique_ptr<kds_np::KDSCache> kds_cache;
    if (kds_np::KDSCache::enabled()) {
        const char* env = std::getenv("VAMP_KDS_ENV");
        if (env) {
            kds_cache = std::make_unique<kds_np::KDSCache>();
            kds_cache->precompute(std::string(env), num_robots_, solution, config.dt);
            log("KDS precomputed in " + std::to_string(kds_cache->precompute_ms_) + " ms", LogLevel::HLINFO);
        }
    }
    // === End KDS integration ==="""
    src = src.replace(sig, inject_after_sig, 1)
    print("  Injected KDSCache precompute at findCollisionDepsParallel start")
else:
    print("  WARN: could not find findCollisionDepsParallel signature exactly")

# 3b. Replace the checkCollision inside the parallel block
old_check = '''collision_results[idx] = std::getenv("VAMP_NO_CC") ? false : instance->checkCollision({node_i->pose, check_nodes[idx]->pose}, true);'''
new_check = '''collision_results[idx] = std::getenv("VAMP_NO_CC") ? false :
                    (kds_cache ? kds_cache->query(i, j, node_i->timeStep, check_nodes[idx]->timeStep) :
                                 instance->checkCollision({node_i->pose, check_nodes[idx]->pose}, true));'''
if old_check in src:
    src = src.replace(old_check, new_check, 1)
    print("  Patched parallel checkCollision at line ~636")
else:
    print("  WARN: could not find parallel checkCollision to patch")

# 3c. Also patch findCollisionDeps (non-parallel) checkCollision at line ~518
old_single = '''bool _coll = std::getenv("VAMP_NO_CC") ? false : instance->checkCollision({node_i->pose, node_j->pose}, true);'''
new_single = '''bool _coll = std::getenv("VAMP_NO_CC") ? false :
                        (kds_np::KDSCache::enabled() ? false : instance->checkCollision({node_i->pose, node_j->pose}, true));'''
# Only patch if enabling KDS in the non-parallel path (skip for now)
# For simplicity, keep it unchanged - findCollisionDepsParallel is the one called

with open(path, 'w') as f:
    f.write(src)
print("  Done writing tpg.cpp")
PYEOF

echo ""
echo "=== 4. Verify patches ==="
echo "-- Header:"
ls -la "$HEADER_DEST"
echo "-- Include:"
grep -n "kds_narrow_phase.hpp" "$TPG_CPP"
echo "-- KDSCache in tpg.cpp:"
grep -c "kds_cache\|KDSCache" "$TPG_CPP"
echo ""
echo "=== ALL PATCHES APPLIED ==="
echo ""
echo "=== NEXT STEPS ==="
echo "  cd $VAMP_CORE/build"
echo "  touch $TPG_CPP"
echo "  make mr_planner_core_plan -j4 2>&1 | tail -15"
echo "  cp mr_planner_core_plan /usr/local/bin/"
echo ""
echo "  # 跑 KDS 整合版 benchmark (需要 VAMP_KDS_ENV per scene, 我幫你寫)"
echo "  # 見 run_kds_integrated_bench.sh"
