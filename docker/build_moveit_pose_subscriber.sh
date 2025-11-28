#!/bin/bash
# Build moveit_pose_subscriber package inside the container

echo "======================================"
echo "Building moveit_pose_subscriber package"
echo "======================================"
echo ""

# Check if we're in the container
if [ ! -d "/workspace/ros2_ws" ]; then
    echo "Error: Must be run inside the container"
    echo "Run: docker exec -it ws200_robot bash"
    exit 1
fi

cd /workspace/ros2_ws

echo "Building moveit_pose_subscriber package..."
colcon build --packages-select moveit_pose_subscriber --symlink-install

if [ $? -eq 0 ]; then
    echo ""
    echo "======================================"
    echo "✓ Build successful!"
    echo "======================================"
    echo ""
    echo "Source the workspace:"
    echo "  source install/setup.bash"
    echo ""
    echo "Launch the node:"
    echo "  ros2 launch moveit_pose_subscriber moveit_pose_subscriber.launch.py"
    echo ""
else
    echo ""
    echo "======================================"
    echo "✗ Build failed!"
    echo "======================================"
    exit 1
fi
