# SPDX-FileCopyrightText: 2026 TSUKADA HAYATO
# SPDX-License-Identifier: BSD-3-Clause

import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float64


class SensorStats(Node):
    def __init__(self):
        super().__init__('sensor_stats')
        self.values = []
        self.window_size = 10
        self.sub = self.create_subscription(
            Float64,
            'sensor_value',
            self.cb,
            10,
        )
        self.pub_mean = self.create_publisher(Float64, 'sensor_mean', 10)
        self.pub_variance = self.create_publisher(
            Float64, 'sensor_variance', 10
        )
        self.pub_max = self.create_publisher(Float64, 'sensor_max', 10)
        self.pub_min = self.create_publisher(Float64, 'sensor_min', 10)

    def cb(self, msg):
        if not math.isfinite(msg.data):
            return
        self.values.append(msg.data)
        if len(self.values) > self.window_size:
            self.values.pop(0)
        self.get_logger().info(f'values: {self.values}')
        mean = self.calc_mean()
        self.get_logger().info(f'mean: {mean}')
        variance = self.calc_variance()
        self.get_logger().info(f'variance: {variance}')
        max_val = self.calc_max()
        self.get_logger().info(f'max: {max_val}')
        min_val = self.calc_min()
        self.get_logger().info(f'min: {min_val}')
        self.pub_mean.publish(Float64(data=float(mean)))
        self.pub_variance.publish(Float64(data=float(variance)))
        self.pub_max.publish(Float64(data=float(max_val)))
        self.pub_min.publish(Float64(data=float(min_val)))

    def calc_mean(self):
        if len(self.values) == 0:
            return None
        return sum(self.values) / len(self.values)

    def calc_variance(self):
        if len(self.values) == 0:
            return None
        mean = self.calc_mean()
        total = 0.0
        for v in self.values:
            d = v - mean
            total += d * d
        return total / len(self.values)

    def calc_max(self):
        if len(self.values) == 0:
            return None
        return max(self.values)

    def calc_min(self):
        if len(self.values) == 0:
            return None
        return min(self.values)


def main():
    rclpy.init()
    node = SensorStats()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == '__main__':
    main()
