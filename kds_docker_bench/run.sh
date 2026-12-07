#!/bin/bash
set -e

# Run KDS fair benchmark in mr_shortcut1 Docker container.
# Assumes this script is at /tmp/kds_bench/ inside container.

cd "$(dirname "$0")"

echo "===================================================================="
echo "Step 1: Precompute link positions (Python FK)"
echo "===================================================================="
python3 precompute_lp.py

echo ""
echo "===================================================================="
echo "Step 2: Compile C++ KDS"
echo "===================================================================="
make clean
make

echo ""
echo "===================================================================="
echo "Step 3: Run C++ KDS benchmark on same hardware as VAMP-MR"
echo "===================================================================="
./dist_kds scene_data 100 | tee /tmp/kds_bench_output.log

echo ""
echo "===================================================================="
echo "DONE — output saved to /tmp/kds_bench_output.log"
echo "===================================================================="
