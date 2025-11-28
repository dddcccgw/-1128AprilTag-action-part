#!/usr/bin/env python3
"""
Launch file for MoveIt2 Pose Subscriber node.

This node subscribes to:
  - /moveit_start_pose (geometry_msgs/PoseStamped)
  - /moveit_target_pose (geometry_msgs/PoseStamped)

And uses the existing MoveIt2 stack to plan and execute motion.
"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Generate launch description for MoveIt pose subscriber."""
    
    moveit_pose_subscriber_node = Node(
        package='moveit_pose_subscriber',
        executable='moveit_pose_subscriber',
        name='moveit_pose_subscriber',
        output='screen',
        parameters=[{
            'use_sim_time': False,
        }],
        remappings=[
            ('/vx300s/joint_states', '/vx300s/joint_states'),
        ],
    )
    
    return LaunchDescription([
        moveit_pose_subscriber_node,
    ])
