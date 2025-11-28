#!/usr/bin/env python3
"""
MoveIt2 Motion Control Node

This file handles ONLY robot motion control using MoveIt2.
It runs in a separate container from the AprilTag system.

Responsibilities:
  - Subscribe to:
        /moveit_start_pose    (geometry_msgs/PoseStamped)
        /moveit_target_pose   (geometry_msgs/PoseStamped)
  - When a start pose is received:
        → set the MoveIt robot state accordingly.
  - When a target pose is received:
        → request a MoveIt plan
        → execute the trajectory.

Scope:
  subscribing → planning → executing
  Nothing else.
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import JointState

from moveit.planning import MoveItPy


class MoveItPoseSubscriber(Node):
    """
    MoveIt2 motion control interface.
    Subscribes to pose commands and executes motion plans.
    """

    def __init__(self):
        super().__init__('moveit_pose_subscriber')
        
        self.get_logger().info('Initializing MoveIt2 Pose Subscriber...')
        
        # State tracking
        self.current_joint_state = None
        
        # Initialize MoveItPy interface
        self._init_moveit()
        
        # Subscribe to pose command topics
        self.start_pose_sub = self.create_subscription(
            PoseStamped,
            '/moveit_start_pose',
            self.start_pose_callback,
            10
        )
        
        self.target_pose_sub = self.create_subscription(
            PoseStamped,
            '/moveit_target_pose',
            self.target_pose_callback,
            10
        )
        
        # Subscribe to joint states for state monitoring
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/vx300s/joint_states',
            self.joint_state_callback,
            10
        )
        
        self.get_logger().info('MoveIt2 Pose Subscriber ready!')
        self.get_logger().info('Listening on:')
        self.get_logger().info('  - /moveit_start_pose')
        self.get_logger().info('  - /moveit_target_pose')

    def _init_moveit(self):
        """Initialize MoveItPy interface to existing MoveIt2 stack."""
        try:
            # Connect to existing MoveIt2 configuration
            # MoveItPy provides the Python interface to MoveIt2
            self.moveit = MoveItPy(node_name="moveit_py_interface")
            
            # Get the planning component for the robot arm
            # This interfaces with the move_group node
            self.arm = self.moveit.get_planning_component("interbotix_arm")
            
            self.get_logger().info('✓ Connected to MoveIt2 planning component: interbotix_arm')
            
        except Exception as e:
            self.get_logger().error(f'✗ Failed to initialize MoveItPy: {e}')
            self.get_logger().warn('Will attempt to reconnect on first pose command')
            self.moveit = None
            self.arm = None

    def joint_state_callback(self, msg: JointState):
        """
        Monitor current joint states.
        Stores the latest joint state for reference.
        """
        self.current_joint_state = msg

    def start_pose_callback(self, msg: PoseStamped):
        """
        Handle start pose command.
        Sets the robot's planning start state for subsequent motion planning.
        
        Args:
            msg: Start pose as PoseStamped
        """
        self.get_logger().info('━━━ Received START pose command ━━━')
        self.get_logger().info(f'  Frame: {msg.header.frame_id}')
        self.get_logger().info(f'  Position: [{msg.pose.position.x:.3f}, '
                              f'{msg.pose.position.y:.3f}, '
                              f'{msg.pose.position.z:.3f}]')
        
        if not self._check_moveit_ready():
            return
        
        try:
            # Set the start state for subsequent planning operations
            # This tells MoveIt2 where to start planning from
            self.arm.set_start_state_to_current_state()
            self.get_logger().info('✓ Start state set to current robot state')
            
        except Exception as e:
            self.get_logger().error(f'✗ Failed to set start pose: {e}')

    def target_pose_callback(self, msg: PoseStamped):
        """
        Handle target pose command.
        Plans a trajectory to the target pose and executes it.
        
        Args:
            msg: Target pose as PoseStamped
        """
        self.get_logger().info('━━━ Received TARGET pose command ━━━')
        self.get_logger().info(f'  Frame: {msg.header.frame_id}')
        self.get_logger().info(f'  Position: [{msg.pose.position.x:.3f}, '
                              f'{msg.pose.position.y:.3f}, '
                              f'{msg.pose.position.z:.3f}]')
        
        if not self._check_moveit_ready():
            return
        
        self._plan_and_execute(msg)

    def _check_moveit_ready(self) -> bool:
        """
        Verify MoveIt2 connection is ready.
        Attempts reconnection if not initialized.
        
        Returns:
            True if MoveIt2 is ready, False otherwise
        """
        if self.moveit is None or self.arm is None:
            self.get_logger().error('MoveIt2 not initialized. Attempting reconnection...')
            self._init_moveit()
            
            if self.moveit is None or self.arm is None:
                self.get_logger().error('✗ MoveIt2 connection failed. Is move_group running?')
                return False
        
        return True

    def _plan_and_execute(self, target_pose: PoseStamped):
        """
        Plan a trajectory to the target pose and execute it.
        
        Workflow:
          1. Set the goal pose for the end-effector
          2. Request MoveIt2 to compute a collision-free trajectory
          3. If planning succeeds, execute the trajectory
        
        Args:
            target_pose: Target end-effector pose
        """
        try:
            self.get_logger().info('▸ Planning motion to target pose...')
            
            # Step 1: Set the goal pose for the end-effector link
            self.arm.set_goal_state(
                pose_stamped_msg=target_pose,
                pose_link="ee_gripper_link"
            )
            
            # Step 2: Request motion plan from MoveIt2
            self.get_logger().info('▸ Computing collision-free trajectory...')
            plan_result = self.arm.plan()
            
            if plan_result:
                self.get_logger().info('✓ Motion plan found!')
                
                # Step 3: Execute the planned trajectory
                self.get_logger().info('▸ Executing trajectory...')
                robot_trajectory = plan_result.trajectory
                
                # Send trajectory to controller for execution
                success = self.moveit.execute(
                    robot_trajectory,
                    controllers=["arm_controller"]
                )
                
                if success:
                    self.get_logger().info('✓ Motion executed successfully!')
                else:
                    self.get_logger().error('✗ Motion execution failed')
            else:
                self.get_logger().error('✗ Failed to find valid motion plan')
                self.get_logger().warn('  → Target pose may be unreachable or in collision')
                
        except Exception as e:
            self.get_logger().error(f'✗ Planning/execution error: {e}')
            import traceback
            self.get_logger().error(traceback.format_exc())


def main(args=None):
    """
    Main entry point for the MoveIt2 pose subscriber node.
    Initializes ROS2, creates the node, and spins until shutdown.
    """
    rclpy.init(args=args)
    
    node = None
    try:
        node = MoveItPoseSubscriber()
        rclpy.spin(node)
    except KeyboardInterrupt:
        if node:
            node.get_logger().info('Shutting down MoveIt2 Pose Subscriber...')
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()
    finally:
        if node:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
