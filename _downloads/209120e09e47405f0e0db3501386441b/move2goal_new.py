import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Bool


def yaw_from_quaternion(q) -> float:
    """Return the yaw (rotation about the z axis) of a geometry_msgs Quaternion, in radians."""
    # TODO: yaw = atan2(2(wz + xy), 1 - 2(y^2 + z^2))
    return 0.0


def normalize_angle(a: float) -> float:
    """Wrap an angle to the range [-pi, pi)."""
    return (a + math.pi) % (2.0 * math.pi) - math.pi


class MoveToGoal(Node):
    """
    Drive the robot to a goal (x, y, yaw) expressed in the odometry frame.

    The pose comes ONLY from /odom (on the TurtleBot3 its yaw is built from the IMU).
    Reset the odometry to the origin before every run:

        ros2 service call /reset_odometry std_srvs/srv/Trigger

    States: ROTATE_TO_GOAL -> MOVE_FORWARD -> ROTATE_TO_FINAL -> GOAL_REACHED
    """

    def __init__(self):
        super().__init__("move_to_goal")

        # TODO: Publisher for velocity commands (Twist on /cmd_vel)

        # TODO: Subscriber to /odom (Odometry) -> self.odom_callback

        # TODO: Subscriber to /ctrl_relinq (Bool, queue size 1) -> self.ctrl_relinq_callback

        # Current pose in the odometry frame
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0

        self.has_control = False

        # Goal position and final orientation
        self.goal_x = -0.61
        self.goal_y = 0.61
        self.goal_yaw = math.radians(0)

        self.state = "ROTATE_TO_GOAL"

        # TODO: Timer that calls self.control_loop every 0.1 s

    def odom_callback(self, msg: Odometry) -> None:
        # TODO: store x, y from msg.pose.pose.position
        # TODO: store yaw using yaw_from_quaternion(msg.pose.pose.orientation)
        pass

    def ctrl_relinq_callback(self, relinq_msg: Bool) -> None:
        # TODO: update self.has_control
        if self.has_control:
            self.get_logger().info("move2goal has taken control")
        else:
            self.get_logger().info("move2goal has lost control")

    def control_loop(self) -> None:
        if not self.has_control:
            return

        cmd = Twist()

        # TODO: error_x, error_y, distance to the goal
        error_x = 0.0
        error_y = 0.0
        distance = 0.0

        # TODO: angle_error = (heading toward the goal) - self.yaw, wrapped with normalize_angle
        angle_error = 0.0

        if self.state == "ROTATE_TO_GOAL":
            if abs(angle_error) > 0.05:
                cmd.angular.z = 0.3 * angle_error
            else:
                self.state = "MOVE_FORWARD"
            self.get_logger().info(
                f"yaw={math.degrees(self.yaw):.2f}, angle_error={math.degrees(angle_error):.2f}")

        elif self.state == "MOVE_FORWARD":
            self.get_logger().info(f"x={self.x:.3f}, y={self.y:.3f}, distance={distance:.3f}")
            # TODO: drive at 0.15 m/s while distance > 0.15, then go to ROTATE_TO_FINAL

        elif self.state == "ROTATE_TO_FINAL":
            # TODO: final_angle_error = normalize_angle(self.goal_yaw - self.yaw)
            final_angle_error = 0.0
            self.get_logger().info(
                f"yaw={math.degrees(self.yaw):.2f}, final_angle_error={math.degrees(final_angle_error):.2f}")
            # TODO: rotate with 0.5 * final_angle_error while |error| > 0.05, then go to GOAL_REACHED

        elif self.state == "GOAL_REACHED":
            self.get_logger().info("Goal reached!", once=True)

        # TODO: publish cmd (an all-zero Twist stops the robot)


def main(args=None):
    rclpy.init(args=args)
    node = MoveToGoal()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
