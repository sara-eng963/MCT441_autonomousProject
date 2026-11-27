#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException


class ObstacleNode(Node):

    def __init__(self):
        super().__init__('obstacle_node')
        self.get_logger().info('obstacle_node started')


def main():
    rclpy.init()
    node = ObstacleNode()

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
