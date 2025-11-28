#!/usr/bin/env python3
"""
Test script for MoveIt2 Pose Subscriber

Sends sample pose commands to test the MoveIt2 control interface.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
import time


class PoseCommandTester(Node):
    """Simple test node to publish pose commands."""

    def __init__(self):
        super().__init__('pose_command_tester')
        
        self.target_pub = self.create_publisher(
            PoseStamped,
            '/moveit_target_pose',
            10
        )
        
        self.get_logger().info('Pose Command Tester ready!')
        self.get_logger().info('Will send test poses...')

    def send_test_pose(self, x, y, z, description):
        """Send a test target pose."""
        msg = PoseStamped()
        msg.header.frame_id = 'vx300s/base_link'
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.pose.position.x = x
        msg.pose.position.y = y
        msg.pose.position.z = z
        
        # Keep end-effector pointing down
        msg.pose.orientation.x = 0.0
        msg.pose.orientation.y = 0.0
        msg.pose.orientation.z = 0.0
        msg.pose.orientation.w = 1.0
        
        self.get_logger().info(f'Sending: {description}')
        self.get_logger().info(f'  Position: [{x:.3f}, {y:.3f}, {z:.3f}]')
        
        self.target_pub.publish(msg)

    def run_test_sequence(self):
        """Run a sequence of test poses."""
        test_poses = [
            (0.25, 0.0, 0.25, 'Center forward, high'),
            (0.25, 0.1, 0.20, 'Slight right, medium'),
            (0.25, -0.1, 0.20, 'Slight left, medium'),
            (0.30, 0.0, 0.15, 'Far forward, low'),
        ]
        
        for x, y, z, desc in test_poses:
            self.send_test_pose(x, y, z, desc)
            self.get_logger().info('Waiting 5 seconds before next pose...')
            time.sleep(5.0)
        
        self.get_logger().info('Test sequence complete!')


def main(args=None):
    """Main entry point."""
    rclpy.init(args=args)
    
    node = PoseCommandTester()
    
    try:
        # Give time for publishers to connect
        time.sleep(1.0)
        
        # Run test sequence
        node.run_test_sequence()
        
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
