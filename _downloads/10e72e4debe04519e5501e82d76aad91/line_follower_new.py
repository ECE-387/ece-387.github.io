import numpy as np
import rclpy
from geometry_msgs.msg import Twist, Vector3
from rclpy.node import Node
from std_msgs.msg import Bool


class LineFollower(Node):
    """
    Input : /wall_error (Vector3: x = lateral offset [m], y = heading error [rad]),
            both positive when the centre line is to the robot's left.
    Output: /cmd_vel with a constant forward speed and angular speed = kh*heading + kd*offset
    """

    def __init__(self):
        super().__init__("line_follower")

        self.has_control = False
        self.ctrl_sub = self.create_subscription(Bool, "/ctrl_relinq", self.ctrl_relinq_callback, 1)

        # TODO: subscribe to 'wall_error' (Vector3) -> self.follow_line
        self.error_sub = None

        self.cmd_vel_pub = self.create_publisher(Twist, "/cmd_vel", 10)

        self.forward_speed = 0.1  # m/s
        # TODO: pick controller gains (start small and tune on the robot)
        self.kh = 0.0  # heading gain   [rad/s per rad]
        self.kd = 0.0  # distance gain  [rad/s per m]
        self.max_turn = 1.0  # rad/s

    def ctrl_relinq_callback(self, relinq_msg: Bool) -> None:
        self.has_control = relinq_msg.data
        self.get_logger().info(
            "line_follower has taken the control" if self.has_control else "line_follower has lost the control")

    def follow_line(self, error: Vector3) -> None:
        if not self.has_control:
            return

        offset, heading = error.x, error.y

        # TODO: gamma = kh * heading + kd * offset, limited to [-max_turn, max_turn] (np.clip)
        gamma = 0.0

        self.get_logger().debug(f"offset={offset:.3f}, heading={heading:.3f}, gamma={gamma:.3f}")

        # TODO: publish a Twist with linear.x = self.forward_speed and angular.z = gamma


def main(args=None):
    rclpy.init(args=args)
    node = LineFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
