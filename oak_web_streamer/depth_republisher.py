#!/usr/bin/env python3

"""Depth image republisher for OAK-D cameras.

Subscribes to raw depth images and publishes JPEG-compressed 8-bit
grayscale images for viewing in RViz over WiFi.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage, Image
from cv_bridge import CvBridge, CvBridgeError
import cv2


class DepthRepublisher(Node):
    """Convert 16-bit depth to 8-bit grayscale for efficient streaming."""

    def __init__(self):
        super().__init__('depth_republisher')
        self.bridge = CvBridge()

        # Declare parameters
        self.declare_parameter('input_topic', '/oak/stereo/image_raw')
        self.declare_parameter('output_topic', '/oak/stereo/depth_gray/compressed')
        self.declare_parameter('max_depth_mm', 5000)
        self.declare_parameter('jpeg_quality', 75)

        self.input_topic = self.get_parameter('input_topic').value
        self.output_topic = self.get_parameter('output_topic').value
        self.max_depth_mm = self.get_parameter('max_depth_mm').value
        self.jpeg_quality = self.get_parameter('jpeg_quality').value
        if self.max_depth_mm <= 0:
            raise ValueError('max_depth_mm must be greater than zero')
        if not 0 <= self.jpeg_quality <= 100:
            raise ValueError('jpeg_quality must be between 0 and 100')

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

        self.publisher = self.create_publisher(
            CompressedImage,
            self.output_topic,
            qos_profile
        )

        self.get_logger().info(
            f"Depth republisher started: {self.input_topic} -> {self.output_topic}"
        )
        self.frame_count = 0

    def depth_callback(self, msg):
        """Convert depth to grayscale JPEG and republish."""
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

            success, jpeg = cv2.imencode(
                '.jpg', cv_image_8bit, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality]
            )
            if not success:
                self.get_logger().error('Failed to encode depth image as JPEG')
                return

            ros_image = CompressedImage()
            ros_image.header = msg.header
            ros_image.format = 'mono8; jpeg compressed mono8'
            ros_image.data = jpeg.tobytes()

            self.publisher.publish(ros_image)
            self.frame_count += 1

            if self.frame_count % 100 == 0:
                self.get_logger().debug(f"Republished {self.frame_count} frames")

        except (CvBridgeError, cv2.error) as e:
            self.get_logger().error(f"Error processing depth frame: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = DepthRepublisher()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()
