#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException


class ControllerNode(Node):

    def __init__(self):
        super().__init__('controller_node')
        self.get_logger().info('controller_node started')


def main():
    rclpy.init()
    node = ControllerNode()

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
