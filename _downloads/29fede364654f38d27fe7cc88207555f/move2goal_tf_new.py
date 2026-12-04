import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Bool
from std_srvs.srv import Trigger


def yaw_from_quaternion(q) -> float:
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                      1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def normalize_angle(a: float) -> float:
    return (a + math.pi) % (2.0 * math.pi) - math.pi


class MoveToGoalTF(Node):
    """
    Drive to waypoints given in a fixed WORLD frame {W}, while the robot only knows its
    own odometry frame {O}. {O} has its origin at the robot's pose at the last
    /reset_odometry, and that pose in {W} is (start_x, start_y, start_yaw).
    """

    def __init__(self):
        super().__init__("move_to_goal_tf")

        self.cmd_vel_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.odom_sub = self.create_subscription(Odometry, "/odom", self.odom_callback, 10)
        self.ctrl_sub = self.create_subscription(Bool, "/ctrl_relinq", self.ctrl_relinq_callback, 1)

        # TODO: Service SERVER: type Trigger, name '/restart_goal', callback self.restart_callback
        self.restart_srv = None

        # TODO: Service CLIENT: type Trigger, name '/reset_odometry' (offered by the robot)
        self.reset_client = None

        # Pose in the odometry frame {O}
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.has_control = False
        self.resetting = False  # True while waiting for /reset_odometry to answer

        # Pose of {O} in the world frame {W}: where the robot started (tile coordinates, metres)
        self.start_x = 0.61
        self.start_y = 0.0
        self.start_yaw = math.radians(90)

        # Waypoints in {W}: (x, y, yaw)
        self.waypoints = [
            (0.00, 1.22, math.radians(0)),
            (1.22, 1.22, math.radians(-90)),
        ]
        self.wp_index = 0
        self.state = "ROTATE_TO_GOAL"

        self.timer = self.create_timer(0.1, self.control_loop)

    # ---------------- frame transformations ----------------
    def world_to_odom(self, wx: float, wy: float, wyaw: float):
        """Express a world-frame pose in the odometry frame."""
        # TODO: dx, dy = displacement from the start position
        # TODO: rotate it by the TRANSPOSE (inverse) of the start rotation
        # TODO: oyaw = normalize_angle(wyaw - self.start_yaw)
        return 0.0, 0.0, 0.0

    def odom_to_world(self, ox: float, oy: float, oyaw: float):
        """Express an odometry-frame pose in the world frame."""
        # TODO: rotate by the start rotation, then add the start position
        # TODO: wyaw = normalize_angle(self.start_yaw + oyaw)
        return 0.0, 0.0, 0.0

    # ---------------- callbacks ----------------
    def odom_callback(self, msg: Odometry) -> None:
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        self.yaw = yaw_from_quaternion(msg.pose.pose.orientation)

    def ctrl_relinq_callback(self, relinq_msg: Bool) -> None:
        self.has_control = relinq_msg.data

    def restart_callback(self, request: Trigger.Request, response: Trigger.Response) -> Trigger.Response:
        if not self.reset_client.service_is_ready():
            response.success = False
            response.message = "/reset_odometry is not available"
            return response

        # TODO 1: where is the robot in the WORLD frame right now? Store it in
        #         self.start_x, self.start_y, self.start_yaw (use odom_to_world).

        # TODO 2: self.resetting = True, then call /reset_odometry with call_async and
        #         add_done_callback(self.reset_done_callback). Never block inside a callback.

        # TODO 3: advance self.wp_index (but not past the last waypoint) and set
        #         self.state back to "ROTATE_TO_GOAL"

        response.success = True
        response.message = "restarting"
        return response

    def reset_done_callback(self, future) -> None:
        self.resetting = False
        try:
            result = future.result()
            self.get_logger().info(f"/reset_odometry: {result.message or result.success}")
        except Exception as e:  # noqa: BLE001
            self.get_logger().error(f"/reset_odometry failed: {e}")

    # ---------------- control ----------------
    def control_loop(self) -> None:
        if not self.has_control or self.resetting:
            return

        cmd = Twist()
        wx, wy, wyaw = self.waypoints[self.wp_index]

        # TODO: convert the current waypoint into the odometry frame
        goal_x, goal_y, goal_yaw = 0.0, 0.0, 0.0

        # TODO: same state machine as Lab 6, using goal_x, goal_y, goal_yaw (odometry frame)

        self.cmd_vel_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = MoveToGoalTF()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
