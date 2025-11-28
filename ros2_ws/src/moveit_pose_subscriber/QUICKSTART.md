# Quick Start Guide - MoveIt2 Pose Subscriber

## What You Have

A clean MoveIt2 control interface that:
- Subscribes to pose topics
- Plans and executes robot motion
- Works with existing MoveIt2 stack
- NO vision/AprilTag logic (kept separate)

## Quick Test (3 Steps)

### 1. Build Package (in container)
```bash
docker exec -it ws200_robot bash
cd /workspace/ros2_ws
colcon build --packages-select moveit_pose_subscriber --symlink-install
source install/setup.bash
```

### 2. Launch System (2 terminals)

**Terminal 1 - MoveIt2:**
```bash
docker exec -it ws200_robot bash
ros2 launch interbotix_xsarm_moveit xsarm_moveit.launch.py \
  robot_model:=vx300s \
  hardware_type:=actual \
  use_rviz:=false
```

Wait for: `"You can start planning now!"`

**Terminal 2 - Pose Subscriber:**
```bash
docker exec -it ws200_robot bash
cd /workspace/ros2_ws
source install/setup.bash
ros2 launch moveit_pose_subscriber moveit_pose_subscriber.launch.py
```

⚠️ **Important:** Must run inside container! MoveIt2 Python bindings are not available on host.

Wait for: `"MoveIt2 Pose Subscriber ready!"`

### 3. Send Test Command

**Terminal 3:**
```bash
docker exec -it ws200_robot bash
source /workspace/ros2_ws/install/setup.bash

# Send a target pose
ros2 topic pub --once /moveit_target_pose geometry_msgs/PoseStamped "{
  header: {frame_id: 'vx300s/base_link'},
  pose: {
    position: {x: 0.25, y: 0.0, z: 0.2},
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
  }
}"
```

**Expected:** Robot should plan and move to the target pose.

## Automated Test

Run the test sequence:
```bash
source /workspace/ros2_ws/install/setup.bash
ros2 run moveit_pose_subscriber test_pose_commands
```

This will send 4 test poses with 5-second delays.

## Topics Reference

### Subscribe (Input)
- `/moveit_start_pose` - Set planning start state
- `/moveit_target_pose` - Execute motion to this pose

### Monitor
- `/vx300s/joint_states` - Current robot state

## Architecture

```
┌─────────────────────┐
│ External Vision     │ (Not included - your responsibility)
│ (AprilTag/Camera)   │
└──────────┬──────────┘
           │ publishes poses
           ▼
    /moveit_target_pose
           │
           ▼
┌─────────────────────┐
│ moveit_pose_       │
│ subscriber         │ (This package)
│                    │
└──────────┬──────────┘
           │ uses
           ▼
┌─────────────────────┐
│ move_group         │ (Existing MoveIt2)
│ (MoveIt2)          │
└──────────┬──────────┘
           │ commands
           ▼
┌─────────────────────┐
│ Hardware Interface │ (Existing ros2_control)
│ (Dynamixel)        │
└─────────────────────┘
```

## Files Created

```
ros2_ws/src/moveit_pose_subscriber/
├── moveit_pose_subscriber/
│   ├── __init__.py
│   ├── moveit_pose_subscriber.py    # Main node (~200 lines)
│   └── test_pose_commands.py        # Test utility
├── launch/
│   └── moveit_pose_subscriber.launch.py
├── README.md                         # Full documentation
├── IMPLEMENTATION.md                 # Design details
├── QUICKSTART.md                     # This file
├── package.xml
├── setup.py
└── setup.cfg
```

## Troubleshooting

**"MoveIt2 not initialized"**
- Ensure move_group is running first
- Check: `ros2 node list | grep move_group`

**"Failed to find valid motion plan"**
- Target pose may be unreachable
- Check joint limits
- Verify frame_id is correct

**"Could not get robot_info service"**
- Hardware interface not running
- Check USB connection and permissions

## Next Steps

1. **Test this basic system** ✓
2. **Add vision node** (separate package) for AprilTag detection
3. **Integrate** by having vision node publish to `/moveit_target_pose`

---

**Key Point:** This node does ONE thing well - motion control.  
Vision/detection should be in a separate node/package.
