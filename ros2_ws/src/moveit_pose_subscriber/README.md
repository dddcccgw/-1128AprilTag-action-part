# MoveIt Pose Subscriber Package

Clean MoveIt2 control interface for ViperX-300S robotic arm.

## Overview

This package provides a focused ROS2 node that:
- Subscribes to pose commands via ROS2 topics
- Plans motion using existing MoveIt2 stack
- Executes trajectories on the real robot

## Architecture

### Responsibilities
- ✅ Subscribe to `/moveit_start_pose` and `/moveit_target_pose`
- ✅ Interface with existing MoveIt2 `move_group` node
- ✅ Plan and execute motion to target poses
- ❌ Does NOT handle AprilTag detection
- ❌ Does NOT handle OpenCV vision processing
- ❌ Does NOT modify robot_description or MoveIt configs

### Topics

**Subscribed:**
- `/moveit_start_pose` (geometry_msgs/PoseStamped) - Set planning start state
- `/moveit_target_pose` (geometry_msgs/PoseStamped) - Target pose for motion
- `/vx300s/joint_states` (sensor_msgs/JointState) - Monitor robot state

**Published:**
- Implicitly uses MoveIt2's internal topics for planning/execution

## Usage

### Prerequisites
1. MoveIt2 stack must be running:
   ```bash
   ros2 launch interbotix_xsarm_moveit xsarm_moveit.launch.py \
     robot_model:=vx300s \
     hardware_type:=actual \
     use_rviz:=false
   ```

2. Robot hardware interface must be active

### Launch Node
```bash
ros2 launch moveit_pose_subscriber moveit_pose_subscriber.launch.py
```

### Send Pose Commands

**Set start pose:**
```bash
ros2 topic pub --once /moveit_start_pose geometry_msgs/PoseStamped "{
  header: {frame_id: 'vx300s/base_link'},
  pose: {
    position: {x: 0.3, y: 0.0, z: 0.2},
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
  }
}"
```

**Send target pose:**
```bash
ros2 topic pub --once /moveit_target_pose geometry_msgs/PoseStamped "{
  header: {frame_id: 'vx300s/base_link'},
  pose: {
    position: {x: 0.25, y: 0.1, z: 0.15},
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
  }
}"
```

## Building

```bash
cd /workspace/ros2_ws
colcon build --packages-select moveit_pose_subscriber --symlink-install
source install/setup.bash
```

## Node Details

### moveit_pose_subscriber

**Type:** Python node using rclpy and MoveItPy

**Features:**
- Clean separation of concerns
- Uses existing MoveIt2 infrastructure
- No vision/detection logic
- Focused on motion planning and execution only

**Dependencies:**
- rclpy
- geometry_msgs
- sensor_msgs  
- moveit_msgs
- moveit_ros_planning_interface (MoveItPy)

## Integration

This node is designed to work with external vision systems that:
1. Detect objects/targets (e.g., AprilTag detection)
2. Compute grasp poses
3. Publish poses to `/moveit_start_pose` and `/moveit_target_pose`

The node does NOT implement vision logic—it only handles motion.
