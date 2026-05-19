#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

class SimpleRobotController(Node):
    """Simple ROS2 node that publishes velocity commands."""
    
    def __init__(self):
        super().__init__('simple_robot_controller')
        
        # Create publisher to /cmd_vel topic
        self.publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )
        
        self.get_logger().info('Robot Controller Started!')
        self.get_logger().info('Publishing to /cmd_vel topic')
        
    def publish_velocity(self, linear_x, angular_z, duration=1.0):
        """
        Publish velocity command for specified duration.
        
        Args:
            linear_x: Forward/backward velocity (m/s). Positive = forward
            angular_z: Rotation velocity (rad/s). Positive = counter-clockwise
            duration: How long to publish this command (seconds)
        """
        twist = Twist()
        
        # LINEAR motion (X direction - forward/backward)
        twist.linear.x = linear_x
        twist.linear.y = 0.0
        twist.linear.z = 0.0
        
        # ANGULAR motion (Z axis - rotation around vertical)
        # ✓ IMPORTANT: Use angular.z NOT angular.y!
        # Your wheels rotate on Y axis, but Twist uses Z for yaw (turning)
        # Gazebo's differential drive internally converts this to wheel speeds
        twist.angular.x = 0.0
        twist.angular.y = 0.0  # NOT THIS
        twist.angular.z = angular_z  # USE THIS!
        
        end_time = time.time() + duration
        while time.time() < end_time:
            self.publisher.publish(twist)
            self.get_logger().info(
                f'Publishing: linear_x={linear_x} m/s, angular_z={angular_z} rad/s'
            )
            time.sleep(0.1)
    
    def stop_robot(self):
        """Stop the robot by publishing zero velocity."""
        twist = Twist()
        # All values default to 0.0
        self.publisher.publish(twist)
        self.get_logger().info('Robot stopped!')
    
    def run_demo(self):
        """Run a demonstration of robot movement."""
        
        self.get_logger().info('\n========== MOVEMENT DEMO ==========\n')
        
        # Demo 1: Move forward
        self.get_logger().info('1. Moving FORWARD for 3 seconds...')
        self.publish_velocity(linear_x=5.5, angular_z=0.0, duration=3.0)
        self.stop_robot()
        time.sleep(1.0)
        
        # Demo 2: Move backward
        self.get_logger().info('2. Moving BACKWARD for 3 seconds...')
        self.publish_velocity(linear_x=-3.5, angular_z=0.0, duration=3.0)
        self.stop_robot()
        time.sleep(1.0)
        
        # Demo 3: Turn left (counter-clockwise)
        self.get_logger().info('3. Turning LEFT for 3 seconds...')
        self.publish_velocity(linear_x=0.0, angular_z=1.0, duration=3.0)
        self.stop_robot()
        time.sleep(1.0)
        
        # Demo 4: Turn right (clockwise)
        self.get_logger().info('4. Turning RIGHT for 3 seconds...')
        self.publish_velocity(linear_x=0.0, angular_z=-1.0, duration=3.0)
        self.stop_robot()
        time.sleep(1.0)
        
        # Demo 5: Move forward while turning left (curved path)
        self.get_logger().info('5. Moving FORWARD while turning LEFT...')
        self.publish_velocity(linear_x=0.5, angular_z=0.5, duration=3.0)
        self.stop_robot()
        
        self.get_logger().info('\n========== DEMO COMPLETE ==========\n')


def main(args=None):
    """Main function to run the controller."""
    rclpy.init(args=args)
    
    # Create the controller node
    controller = SimpleRobotController()
    
    try:
        # Run the demo
        controller.run_demo()
        
    except KeyboardInterrupt:
        controller.get_logger().info('Interrupted! Stopping robot...')
        controller.stop_robot()
    
    finally:
        # Cleanup
        controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()