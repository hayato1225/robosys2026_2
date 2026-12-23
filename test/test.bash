#!/bin/bash
# SPDX-FileCopyrightText: 2026 TSUKADA HAYATO
# SPDX-License-Identifier: BSD-3-Clause


dir=~
[ "$1" != "" ] && dir="$1"

if [ -n "$ROS_DISTRO" ] && [ -f "/opt/ros/$ROS_DISTRO/setup.bash" ]; then
    source "/opt/ros/$ROS_DISTRO/setup.bash"
fi

cd "$dir/ros2_ws" || exit 1
colcon build --packages-select robosys2026_2 || exit 1
source "$dir/ros2_ws/install/setup.bash" || exit 1

log="/tmp/robosys2026_2_test.log"
rm -f "$log"

setsid env PYTHONUNBUFFERED=1 ros2 run robosys2026_2 status > "$log" 2>&1 &
node_pid=$!

sleep 3

timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 10.0}"
sleep 1
timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 20.0}"
sleep 1

kill -INT -- -"$node_pid" 2>/dev/null || true
sleep 1
kill -TERM -- -"$node_pid" 2>/dev/null || true
wait "$node_pid" 2>/dev/null || true

cat "$log"

res=0
check() {
    if ! grep -qF "$1" "$log"; then
        echo "NG: $1 not found"
        res=1
    fi
}

check "mean: 10.0"
check "variance: 0.0"
check "max: 10.0"
check "min: 10.0"
check "mean: 15.0"
check "variance: 25.0"
check "max: 20.0"
check "min: 10.0"

[ "$res" = 0 ] && echo "OK"
exit "$res"