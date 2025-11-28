# Troubleshooting: "No module named 'moveit'"

## Problem

```
ModuleNotFoundError: No module named 'moveit'
```

## Cause

You're trying to run the `moveit_pose_subscriber` node **on the host machine**, but MoveIt2 Python bindings are only installed **inside the Docker container**.

## Solution

✅ **Always run inside the container:**

```bash
# Step 1: Enter container
docker exec -it ws200_robot bash

# Step 2: Navigate to workspace
cd /workspace/ros2_ws

# Step 3: Source the workspace
source install/setup.bash

# Step 4: Launch the node
ros2 launch moveit_pose_subscriber moveit_pose_subscriber.launch.py
```

## Quick Reference

### ❌ Wrong (on host)
```bash
# You're here: /home/david/finaltry
ros2 launch moveit_pose_subscriber ...
# ERROR: No module named 'moveit'
```

### ✅ Correct (in container)
```bash
# Step 1: Enter container
docker exec -it ws200_robot bash

# Now you're here: /workspace
ros2 launch moveit_pose_subscriber ...
# SUCCESS!
```

## How to Check Where You Are

```bash
# Check if you're in container
ls /workspace/ros2_ws && echo "✅ In container" || echo "❌ On host"
```

## Full System Launch (2 Terminals)

### Terminal 1 - MoveIt2
```bash
docker exec -it ws200_robot bash
ros2 launch interbotix_xsarm_moveit xsarm_moveit.launch.py \
  robot_model:=vx300s \
  hardware_type:=actual \
  use_rviz:=false
```

### Terminal 2 - Pose Subscriber
```bash
docker exec -it ws200_robot bash
cd /workspace/ros2_ws
source install/setup.bash
ros2 launch moveit_pose_subscriber moveit_pose_subscriber.launch.py
```

## Why Container Only?

The Docker container has:
- ✅ MoveIt2 with Python bindings
- ✅ All ROS2 dependencies
- ✅ Proper Python environment

Your host machine:
- ❌ No MoveIt2 Python bindings
- ❌ Missing dependencies
- ❌ Different ROS2 environment

---

**Remember:** Always use `docker exec -it ws200_robot bash` first!
