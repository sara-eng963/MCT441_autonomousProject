#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException


class LaneNode(Node):

    def __init__(self):
        super().__init__('lane_node')
        self.get_logger().info('lane_node started')


def main():
    rclpy.init()
    node = LaneNode()

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
