#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source "/opt/ros/${ROS_DISTRO:-humble}/setup.bash"
if [[ "${1:-}" != --build-only ]]; then
    if [[ ! -e /etc/ros/rosdep/sources.list.d/20-default.list ]]; then
        if [[ "$EUID" == 0 ]]; then rosdep init; else sudo rosdep init; fi
    fi
    rosdep update --rosdistro "$ROS_DISTRO"
    rosdep install --from-paths . --ignore-src -y
fi
colcon build --symlink-install --packages-select ares_stair_climb
