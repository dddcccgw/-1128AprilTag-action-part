# ViperX-300S Visual Servoing Control System

A visual servoing control system for ViperX-300S robotic arm based on ROS2 Humble, integrating VLPoint vision processing and MoveIt2 motion planning.

## Quick Start

### 1. Build and Start Container

```bash
cd docker
./build.sh    # Build Docker image
./run.sh      # Start container
```

### 2. Enter Container (Open Multiple Terminals)

Each program requires a separate terminal window:

```bash
docker exec -it viperx300s_robot bash
```

### 3. Launch System (Run in separate terminals)

**Terminal 1 - MoveIt2 (Required):**
```bash
ros2 launch interbotix_xsarm_moveit xsarm_moveit.launch.py \
  robot_model:=vx300s \
  hardware_type:=actual \
  use_rviz:=true
```

**Terminal 2 - MoveIt Pose Subscriber:**
```bash
# Inside container
docker exec -it ws200_robot bash
cd /workspace/ros2_ws
source install/setup.bash
ros2 launch moveit_pose_subscriber moveit_pose_subscriber.launch.py
```

This node subscribes to:
- `/moveit_start_pose` (geometry_msgs/PoseStamped) - Set planning start state
- `/moveit_target_pose` (geometry_msgs/PoseStamped) - Target pose for motion execution

### 4. Stop Container

```bash
cd docker
./stop.sh
```

---

## Testing and Verification

### Check Arm Connection

```bash
ros2 launch interbotix_xsarm_control xsarm_control.launch.py robot_model:=vx300s
```

### View Topics

```bash
ros2 topic list
ros2 topic echo /joint_states
```

## Development and Building

Rebuild packages inside the container:

```bash
cd /workspace/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

## Troubleshooting

### Cannot Access USB Devices

```bash
# Add user to dialout group on host
sudo usermod -aG dialout $USER
# Check devices
ls -l /dev/ttyUSB*
```

### RViz2 Not Displaying or Crashing

**Quick Fix:**
```bash
# On host machine
xhost +local:docker
cd docker
./stop.sh && ./run.sh
```

**If RViz2 still crashes, launch without visualization:**
```bash
# Inside container - MoveIt without RViz2
ros2 launch interbotix_xsarm_moveit xsarm_moveit.launch.py \
  robot_model:=vx300s \
  hardware_type:=actual \
  use_rviz:=false
```

**Alternative: Software rendering mode**
```bash
# Inside container - Force software rendering
export LIBGL_ALWAYS_SOFTWARE=1
ros2 launch interbotix_xsarm_moveit xsarm_moveit.launch.py \
  robot_model:=vx300s \
  hardware_type:=actual
```

**For detailed troubleshooting:**
```bash
cd docker
./fix_rviz.sh
```

### Arm Not Responding

Check if joint states are being published:
```bash
ros2 topic echo /joint_states
```

---

## System Architecture

- **OS**: Ubuntu 22.04 + ROS2 Humble
- **Motion Planning**: MoveIt2
- **Vision Processing**: VLPoint + Visual Servoing
- **Hardware**: ViperX-300S + RealSense Camera
