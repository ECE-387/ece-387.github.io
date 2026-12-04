import numpy as np
import rclpy
from geometry_msgs.msg import Point, Vector3
from rclpy.node import Node
from rclpy.qos import QoSDurabilityPolicy, QoSProfile, QoSReliabilityPolicy
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker

MIN_POINTS = 8  # fewest LiDAR points we trust for a line fit


def side_points(angles: np.ndarray, ranges: np.ndarray, lo_deg: float, hi_deg: float) -> np.ndarray:
    """Return the (x, y) points whose bearing is between lo_deg and hi_deg (robot frame)."""
    sel = (angles >= np.radians(lo_deg)) & (angles <= np.radians(hi_deg))
    # TODO: polar -> Cartesian for the selected points: x = r cos(a), y = r sin(a)
    x = np.zeros(sel.sum())
    y = np.zeros(sel.sum())
    return np.column_stack((x, y))


def fit_wall(points: np.ndarray):
    """Least-squares line y = m*x + b through the points; returns (m, b)."""
    # TODO: use np.polyfit(x, y, 1)
    return 0.0, 0.0


def wall_errors(angles: np.ndarray, ranges: np.ndarray):
    """
    Return (lateral_offset, heading_error, left_line, right_line, left_pts, right_pts)
    or None if either wall is not visible.
    Positive values mean the centre line is to the robot's LEFT.
    """
    left = side_points(angles, ranges, 45, 135)
    right = side_points(angles, ranges, -135, -45)
    if len(left) < MIN_POINTS or len(right) < MIN_POINTS:
        return None

    m_left, b_left = fit_wall(left)
    m_right, b_right = fit_wall(right)

    # TODO: lateral_offset = average of the two intercepts (b_left > 0, b_right < 0)
    lateral_offset = 0.0
    # TODO: heading_error  = average of the two wall angles, arctan(m)
    heading_error = 0.0
    return lateral_offset, heading_error, (m_left, b_left), (m_right, b_right), left, right


class WallDetector(Node):
    """
    Publishes:
      /wall_error   geometry_msgs/Vector3   x = lateral offset [m], y = heading error [rad]
      /center_line  Marker (RViz)           /wall_markers  Marker (RViz)
    """

    def __init__(self):
        super().__init__("wall_detector")

        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            durability=QoSDurabilityPolicy.VOLATILE,
            depth=10,
        )
        # TODO: subscribe to /scan (LaserScan) with qos_profile -> self.scan_callback
        self.scan_sub = None

        self.error_pub = self.create_publisher(Vector3, "wall_error", 10)
        self.center_marker_pub = self.create_publisher(Marker, "center_line", 10)
        self.wall_marker_pub = self.create_publisher(Marker, "wall_markers", 10)
        self.get_logger().info("Wall Detector Node Started")

    def scan_callback(self, msg: LaserScan) -> None:
        ranges = np.array(msg.ranges)
        angles = msg.angle_min + np.arange(len(ranges)) * msg.angle_increment
        angles = (angles + np.pi) % (2 * np.pi) - np.pi  # 0 = straight ahead, + = left

        valid = np.isfinite(ranges) & (ranges >= msg.range_min) & (ranges <= msg.range_max)
        result = wall_errors(angles[valid], ranges[valid])
        if result is None:
            self.get_logger().warn("Cannot see both walls", throttle_duration_sec=1.0)
            return

        lateral_offset, heading_error, (m_l, b_l), (m_r, b_r), left, right = result
        self.get_logger().debug(f"offset={lateral_offset:.3f} m, heading={np.degrees(heading_error):.1f} deg")

        # TODO: publish a Vector3 on self.error_pub: x = lateral_offset, y = heading_error

        # RViz: points used for each wall (blue) and the centre line (green)
        self.publish_marker(left[:, 0], left[:, 1], self.wall_marker_pub, [0.0, 0.0, 1.0], 0)
        self.publish_marker(right[:, 0], right[:, 1], self.wall_marker_pub, [0.0, 0.0, 1.0], 1)
        # TODO: centre line y = mid_m * x + mid_b (average the two lines); publish it for x in [-0.3, 0.6]
        #       with self.publish_marker(..., self.center_marker_pub, [0.0, 1.0, 0.0], 0)

    def publish_marker(self, x_vals, y_vals, publisher, color, marker_id: int) -> None:
        marker = Marker()
        marker.header.frame_id = "base_link"
        marker.id = marker_id
        marker.type = Marker.LINE_STRIP
        marker.action = Marker.ADD
        marker.scale.x = 0.02
        marker.color.r, marker.color.g, marker.color.b = color
        marker.color.a = 1.0
        for px, py in zip(x_vals, y_vals):
            p = Point()
            p.x, p.y, p.z = float(px), float(py), 0.0
            marker.points.append(p)
        publisher.publish(marker)


def main(args=None):
    rclpy.init(args=args)
    node = WallDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
