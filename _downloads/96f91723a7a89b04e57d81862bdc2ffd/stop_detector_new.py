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
# Date Created: Mar 21, 2025

# ROS2 node that detects stop signs with a pretrained YOLO network and estimates their distance.
# Runs on the GPU when one is available, otherwise on the CPU.

import cv2
import rclpy
import torch
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from ultralytics import YOLO

STOP_SIGN_CLASS = 11  # index of "stop sign" in the COCO dataset the model was trained on


class StopDetector(Node):
    """Detect stop signs in camera images and publish the distance to each one."""

    # Calibrate these in Part 4 of the lab.
    FOCAL = 1.0        # focal length in pixels
    STOP_WIDTH = 1.0   # real width of the sign in metres

    def __init__(self):
        super().__init__("stop_detector")

        self.declare_parameter("model", "yolov8n.pt")
        self.declare_parameter("conf", 0.5)  # minimum confidence to accept a detection

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = YOLO(self.get_parameter("model").value)
        self.get_logger().info(f"YOLO running on: {self.device}")

        self.bridge = CvBridge()

        # TODO: subscribe to the camera topic '/image_raw' (Image) -> self.camera_callback
        self.image_sub = None

        # TODO: publisher for the distance (Float32) on '/stop_dist'
        self.dist_pub = None

    @classmethod
    def get_distance(cls, width_px: float) -> float:
        """Distance to the sign in metres from its width in pixels: Z = f * Y / y."""
        # TODO: implement using cls.FOCAL and cls.STOP_WIDTH
        return 0.0

    def camera_callback(self, msg: Image) -> None:
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        # Run the network on this frame; only keep stop signs above the confidence threshold.
        results = self.model.predict(
            frame, classes=[STOP_SIGN_CLASS], conf=self.get_parameter("conf").value,
            device=self.device, verbose=False)[0]
        self.get_logger().debug(f"inference: {results.speed['inference']:.1f} ms")

        for box in results.boxes:
            x1, y1, x2, y2 = (int(v) for v in box.xyxy[0])   # corners in pixels
            confidence = float(box.conf[0])

            # TODO: width of the box in pixels, then the distance with self.get_distance
            width_px = 0.0
            distance = 0.0

            # TODO: publish the distance (Float32) on self.dist_pub

            # TODO: draw a red rectangle (cv2.rectangle) and a label such as "STOP 0.62 m (0.91)"
            #       (cv2.putText) on frame

        cv2.imshow("stop_detector", frame)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = StopDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
