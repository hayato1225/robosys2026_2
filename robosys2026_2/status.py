import math
import rclpy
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
            total += (v - mean) ** 2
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
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == '__main__':
    main()