#!/usr/bin/env python3

# BSD 3-Clause License
#
# Copyright (c) 2025, Stan Baek
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# 1. Redistributions of source code must retain the above copyright notice, this
#    list of conditions and the following disclaimer.
#
# 2. Redistributions in binary form must reproduce the above copyright notice,
#    this list of conditions and the following disclaimer in the documentation
#    and/or other materials provided with the distribution.
#
# 3. Neither the name of the copyright holder nor the names of its
#    contributors may be used to endorse or promote products derived from
#    this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#
# Author: Stan Baek
# Date Created: Mar 10, 2025

import numpy as np
import rclpy
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseWithCovarianceStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.node import Node


class MazeNavigator(Node):
    """
    Sends a list of waypoints to Nav2 one at a time with the NavigateToPose action.

    Parameter `initial_pose` (bool, default False):
      - False: use with slam_toolbox. The map frame starts at the robot, no initial pose needed.
      - True : use with a saved map + AMCL. Publishes the robot's start pose on /initialpose.
    """

    def __init__(self):
        super().__init__('maze_navigator')
        self.declare_parameter('initial_pose', False)

        # TODO: Create an action client for the NavigateToPose action, server name 'navigate_to_pose'.
        self.client = 0

        # TODO: Create a publisher for PoseWithCovarianceStamped on '/initialpose' (queue size 10).
        self.initial_pose_publisher = 0

        # Waypoints (x, y, theta): position in metres, orientation in radians.
        self.waypoints = [
            (0.5, 0.0, 0.0),
            (2.34, 0.0, np.pi / 2),
            (2.34, 1.26, np.pi),
            (1.8, 1.26, -np.pi / 2),
            (1.8, 0.54, np.pi),
            (0.0, 0.54, -np.pi / 2),
            (0.0, 0.0, 0.0),
        ]
        self.current_index = 0
        self.retry_timer = None

        if self.get_parameter('initial_pose').value:
            self.publish_initial_pose()

        self.client.wait_for_server()
        self.get_logger().info('Nav2 server available, starting navigation...')
        self.send_next_goal()

    def publish_initial_pose(self):
        """Publish the robot's start pose (map frame) for AMCL."""
        msg = PoseWithCovarianceStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'map'
        msg.pose.pose.position.x = 0.0
        msg.pose.pose.position.y = 0.0
        msg.pose.pose.orientation.z = 0.0  # sin(yaw/2)
        msg.pose.pose.orientation.w = 1.0  # cos(yaw/2)
        msg.pose.covariance[0] = 0.25    # variance in x
        msg.pose.covariance[7] = 0.25    # variance in y
        msg.pose.covariance[35] = 0.068  # variance in yaw

        # TODO: publish the message with self.initial_pose_publisher
        self.get_logger().info('Initial pose published')

    def send_next_goal(self):
        """Send the waypoint at self.current_index to Nav2."""
        if self.current_index >= len(self.waypoints):
            self.get_logger().info('Completed navigating the maze!')
            return

        x, y, theta = self.waypoints[self.current_index]

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y
        goal_msg.pose.pose.orientation.z = float(np.sin(theta / 2))
        goal_msg.pose.pose.orientation.w = float(np.cos(theta / 2))

        self.get_logger().info(f'Sending goal {self.current_index + 1}: ({x}, {y})')

        # TODO: Send the goal asynchronously: send_goal_future = self.client.send_goal_async(goal_msg)
        send_goal_future = None
        # TODO: Attach self.goal_response_callback with add_done_callback

    def goal_response_callback(self, future):
        """Called when Nav2 accepts or rejects the goal."""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn('Goal rejected')
            self.schedule_next_goal(retry=True)
            return

        self.get_logger().info('Goal accepted, waiting for result...')
        result_future = goal_handle.get_result_async()
        # TODO: Attach self.goal_result_callback to result_future with add_done_callback

    def goal_result_callback(self, future):
        """Called when Nav2 finishes the goal (succeeded, aborted or canceled)."""
        status = future.result().status

        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info(f'Goal {self.current_index + 1} reached!')
            self.current_index += 1
            self.schedule_next_goal()
        else:
            self.get_logger().warn(f'Goal {self.current_index + 1} ended with status {status}. Retrying...')
            self.schedule_next_goal(retry=True)

    def schedule_next_goal(self, retry=False):
        """Wait one second WITHOUT blocking the executor (no time.sleep in callbacks), then send a goal."""
        if self.retry_timer is not None:
            self.retry_timer.cancel()
        self.retry_timer = self.create_timer(1.0, self._timer_fired)

    def _timer_fired(self):
        self.retry_timer.cancel()  # one-shot
        self.send_next_goal()


def main():
    rclpy.init()
    node = MazeNavigator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
