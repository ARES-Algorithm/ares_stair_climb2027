#!/usr/bin/env bash
# Run in a clean shell with the intended ROS distribution sourced.
set -eo pipefail
cd "$(dirname "$0")/.."
./scripts/setup.sh --build-only
source install/setup.bash
colcon test --packages-select ares_stair_climb
colcon test-result --verbose
python3 tools/check_ros.py
