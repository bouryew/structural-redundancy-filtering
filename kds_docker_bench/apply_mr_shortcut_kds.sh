#!/bin/bash
# Integrate KDS narrow-phase into mr-shortcut's MoveitInstance::checkCollision.
# When KDS_ENABLED=1 and VAMP_KDS_ENV=<env> are set, mr-shortcut uses KDS
# as broad-phase pre-filter, skipping MoveIt-FCL for obviously safe pairs.
#
# Usage:
#   bash apply_mr_shortcut_kds.sh
#   cd /root/catkin_ws && catkin_make
#
# Then run with KDS_ENABLED=1 VAMP_KDS_ENV=panda_two roslaunch mr-shortcut ...

set -e

MRS_ROOT="/root/catkin_ws/src/mr-shortcut/mr-shortcut"
INSTANCE_CPP="$MRS_ROOT/src/instance.cpp"
INSTANCE_H="$MRS_ROOT/include/instance.h"
HEADER_DEST="$MRS_ROOT/include/kds_narrow_phase.hpp"

echo "=== 1. Copy kds_narrow_phase.hpp into mr-shortcut include ==="
cp /tmp/kds_bench/kds_narrow_phase.hpp "$HEADER_DEST"
echo "  Copied to $HEADER_DEST"

echo ""
echo "=== 2. Add #include to instance.cpp ==="
if ! grep -q "kds_narrow_phase.hpp" "$INSTANCE_CPP"; then
    python3 <<'PYEOF'
import re
path = "/root/catkin_ws/src/mr-shortcut/mr-shortcut/src/instance.cpp"
with open(path) as f: src = f.read()
# Add include after the first #include
src = re.sub(r'(#include [<"][^>"]+[>"])',
             r'\1\n#include "kds_narrow_phase.hpp"',
             src, count=1)
with open(path, 'w') as f: f.write(src)
print("  Added #include")
PYEOF
else
    echo "  Already included"
fi

echo ""
echo "=== 3. Add KDS pre-filter at start of MoveitInstance::checkCollision ==="
python3 <<'PYEOF'
path = "/root/catkin_ws/src/mr-shortcut/mr-shortcut/src/instance.cpp"
with open(path) as f: src = f.read()

# Find function signature
sig = "bool MoveitInstance::checkCollision(const std::vector<RobotPose> &poses, bool self, bool debug) {"
if sig not in src:
    print("  WARN: cannot find MoveitInstance::checkCollision signature")
else:
    # Inject KDS pre-filter right after opening brace
    inject = sig + """
    // === KDS pre-filter (KDS_ENABLED=1 + VAMP_KDS_ENV=<env>) ===
    if (self && poses.size() == 2 &&
        std::getenv("KDS_ENABLED") && std::getenv("VAMP_KDS_ENV")) {
        std::string kds_env(std::getenv("VAMP_KDS_ENV"));
        int a_id = poses[0].robot_id;
        int b_id = poses[1].robot_id;
        double lp_a[27], lp_b[27];
        {
            kds_np::BasePose bp; int dof; bool is_panda;
            kds_np::get_bases(kds_env, a_id, bp, dof, is_panda);
            if (is_panda)
                kds_np::panda_link_positions(poses[0].joint_values.data(),
                    bp.x, bp.y, bp.z, bp.r, bp.p, bp.yaw, lp_a);
            else
                kds_np::gp4_link_positions(poses[0].joint_values.data(),
                    bp.x, bp.y, bp.z, bp.r, bp.p, bp.yaw, lp_a);
        }
        {
            kds_np::BasePose bp; int dof; bool is_panda;
            kds_np::get_bases(kds_env, b_id, bp, dof, is_panda);
            if (is_panda)
                kds_np::panda_link_positions(poses[1].joint_values.data(),
                    bp.x, bp.y, bp.z, bp.r, bp.p, bp.yaw, lp_b);
            else
                kds_np::gp4_link_positions(poses[1].joint_values.data(),
                    bp.x, bp.y, bp.z, bp.r, bp.p, bp.yaw, lp_b);
        }
        double d = kds_np::min_clearance(lp_a, lp_b, 2 * kds_np::CAPSULE_RADIUS);
        constexpr double SAFETY_MARGIN = 0.05;  // 5 cm
        if (d > SAFETY_MARGIN) {
            num_collision_checks_++;
            return false;
        }
    }
    // === End KDS pre-filter ==="""
    src = src.replace(sig, inject, 1)
    with open(path, 'w') as f: f.write(src)
    print("  Patched MoveitInstance::checkCollision with KDS pre-filter")
PYEOF

echo ""
echo "=== 4. Verify patches ==="
echo "-- Header:"
ls -la "$HEADER_DEST"
echo "-- Include line:"
grep -n "kds_narrow_phase.hpp" "$INSTANCE_CPP"
echo "-- KDS code in checkCollision:"
grep -c "KDS pre-filter\|kds_np::" "$INSTANCE_CPP"

echo ""
echo "=== NEXT STEPS ==="
echo "  cd /root/catkin_ws"
echo "  catkin_make 2>&1 | tail -20"
echo ""
echo "  # Test single scene with KDS enabled"
echo "  KDS_ENABLED=1 VAMP_KDS_ENV=panda_two roslaunch mr-shortcut panda_two.launch ..."
