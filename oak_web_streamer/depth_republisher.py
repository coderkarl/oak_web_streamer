#!/usr/bin/env python3

"""Depth image republisher for OAK-D cameras.

Subscribes to raw depth images and republishes as 8-bit grayscale
for efficient viewing in RViz over WiFi. Significantly reduces
bandwidth compared to 16-bit or compressed depth formats.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class DepthRepublisher(Node):
    """Convert 16-bit depth to 8-bit grayscale for efficient streaming."""

    def __init__(self):
        super().__init__('depth_republisher')
        self.bridge = CvBridge()

        # Declare parameters
        self.declare_parameter('input_topic', '/oak/stereo/image_raw')
        self.declare_parameter('output_topic', '/oak/stereo/depth_gray')
        self.declare_parameter('max_depth_mm', 5000)

        self.input_topic = self.get_parameter('input_topic').value
        self.output_topic = self.get_parameter('output_topic').value
        self.max_depth_mm = self.get_parameter('max_depth_mm').value

        # QoS: Best Effort, Keep Last 1 (low latency for FPV)
        qos_profile = rclpy.qos.QoSProfile(
            depth=1,
            reliability=rclpy.qos.ReliabilityPolicy.BEST_EFFORT,
            history=rclpy.qos.HistoryPolicy.KEEP_LAST,
            durability=rclpy.qos.DurabilityPolicy.VOLATILE
        )

        # Subscribe to raw depth
        self.subscription = self.create_subscription(
            Image,
            self.input_topic,
            self.depth_callback,
            qos_profile
        )

        # Publish as 8-bit grayscale
        self.publisher = self.create_publisher(
            Image,
            self.output_topic,
            qos_profile
        )

        self.get_logger().info(
            f"Depth republisher started: {self.input_topic} -> {self.output_topic}"
        )
        self.frame_count = 0

    def depth_callback(self, msg):
        """Convert depth image to 8-bit grayscale and republish."""
        try:
            # Convert ROS Image to OpenCV (16-bit depth)
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='16UC1')

            # Normalize to 0-255 for 8-bit grayscale display
            # Values > max_depth_mm become white (255)
            cv_image_8bit = cv2.convertScaleAbs(
                cv_image,
                alpha=255.0 / self.max_depth_mm
            )
            cv_image_8bit = cv2.medianBlur(cv_image_8bit, 5)

            # Convert back to ROS Image
            ros_image = self.bridge.cv2_to_imgmsg(cv_image_8bit, encoding='mono8')
            ros_image.header = msg.header

            self.publisher.publish(ros_image)
            self.frame_count += 1

            if self.frame_count % 100 == 0:
                self.get_logger().debug(f"Republished {self.frame_count} frames")

        except Exception as e:
            self.get_logger().error(f"Error processing depth frame: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = DepthRepublisher()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()
