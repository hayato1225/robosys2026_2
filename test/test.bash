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
mean_log="/tmp/robosys2026_2_mean.log"
var_log="/tmp/robosys2026_2_variance.log"
max_log="/tmp/robosys2026_2_max.log"
min_log="/tmp/robosys2026_2_min.log"
rm -f "$log" "$mean_log" "$var_log" "$max_log" "$min_log"

setsid env PYTHONUNBUFFERED=1 ros2 run robosys2026_2 sensor_stats > "$log" 2>&1 &
node_pid=$!

sleep 3

timeout 30 ros2 topic echo --once --field data /sensor_mean std_msgs/msg/Float64 > "$mean_log" 2>&1 &
echo_mean_pid=$!
timeout 30 ros2 topic echo --once --field data /sensor_variance std_msgs/msg/Float64 > "$var_log" 2>&1 &
echo_var_pid=$!
timeout 30 ros2 topic echo --once --field data /sensor_max std_msgs/msg/Float64 > "$max_log" 2>&1 &
echo_max_pid=$!
timeout 30 ros2 topic echo --once --field data /sensor_min std_msgs/msg/Float64 > "$min_log" 2>&1 &
echo_min_pid=$!

sleep 5

timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 10.0}"
sleep 1

wait "$echo_mean_pid"
wait "$echo_var_pid"
wait "$echo_max_pid"
wait "$echo_min_pid"

timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 20.0}"
sleep 2

lines_before=$(wc -l < "$log")
timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: .nan}"
timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: .inf}"
timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: -.inf}"
sleep 1
lines_after=$(wc -l < "$log")

for _ in $(seq 1 9); do
    timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 30.0}"
done
sleep 1

timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 1.0e+200}"
sleep 1
timeout 20 ros2 topic pub --once /sensor_value std_msgs/msg/Float64 "{data: 0.0}"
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

check_topic() {
    if ! grep -qx "$2" "$1"; then
        echo "NG: $3 (got: $(cat "$1"))"
        res=1
    fi
}

check_topic "$mean_log" "10.0" "/sensor_mean"
check_topic "$var_log" "0.0" "/sensor_variance"
check_topic "$max_log" "10.0" "/sensor_max"
check_topic "$min_log" "10.0" "/sensor_min"

check "mean: 10.0"
check "variance: 0.0"
check "max: 10.0"
check "min: 10.0"
check "mean: 15.0"
check "variance: 25.0"
check "max: 20.0"
check "min: 10.0"

if [ "$lines_before" != "$lines_after" ]; then
    echo "NG: non-finite values were not ignored ($lines_before -> $lines_after)"
    res=1
fi

check "values: [20.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0, 30.0]"
check "mean: 29.0"
check "variance: 9.0"
check "max: 30.0"
check "min: 20.0"

check "variance: inf"
check "min: 0.0"

if grep -qF "Traceback" "$log"; then
    echo "NG: Traceback found"
    res=1
fi

[ "$res" = 0 ] && echo "OK"
exit "$res"
