#!/usr/bin/env python3

"""Depth image republisher for OAK-D cameras.

Subscribes to raw depth images and publishes compressed 8-bit grayscale
or color images for viewing in RViz over WiFi.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage, Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import numpy as np


def create_depth_colormap(color_start_mm=3000, color_end_mm=10000):
    """Build a BGR lookup table for grayscale to rainbow."""
    transition_half_width_mm = 250
    if color_start_mm <= transition_half_width_mm:
        raise ValueError('color_start_mm must be greater than 250')
    if not color_start_mm + transition_half_width_mm < color_end_mm <= 65535:
        raise ValueError(
            'color_end_mm must be more than 250 mm beyond color_start_mm and at most 65535'
        )

    depth = np.arange(65536, dtype=np.float32)
    gray = np.clip(depth / color_start_mm, 0.0, 1.0) * 255.0
    blend = np.clip(
        (depth - (color_start_mm - transition_half_width_mm)) /
        (2 * transition_half_width_mm), 0.0, 1.0
    )
    depths = np.linspace(color_start_mm + transition_half_width_mm, color_end_mm, 7)
    colors = np.array([
        [0, 0, 255], [0, 128, 255], [0, 255, 255], [0, 255, 0],
        [255, 0, 0], [128, 0, 128], [192, 128, 255],
    ])
    rainbow = np.column_stack([
        np.interp(depth, depths, colors[:, channel]) for channel in range(3)
    ])
    colormap = (1.0 - blend[:, None]) * gray[:, None] + blend[:, None] * rainbow
    return np.rint(colormap).astype(np.uint8)


class DepthRepublisher(Node):
    """Convert 16-bit depth to a compressed visualization."""

    def __init__(self):
        super().__init__('depth_republisher')
        self.bridge = CvBridge()

        # Declare parameters
        self.declare_parameter('input_topic', '/oak/stereo/image_raw')
        self.declare_parameter('output_topic', '/oak/stereo/depth_gray/compressed')
        self.declare_parameter('max_depth_mm', 5000)
        self.declare_parameter('jpeg_quality', 75)
        self.declare_parameter('colorize', False)
        self.declare_parameter('color_start_mm', 3000)
        self.declare_parameter('color_end_mm', 10000)
        self.declare_parameter('compression_format', 'jpeg')

        self.input_topic = self.get_parameter('input_topic').value
        self.output_topic = self.get_parameter('output_topic').value
        self.max_depth_mm = self.get_parameter('max_depth_mm').value
        self.jpeg_quality = self.get_parameter('jpeg_quality').value
        self.colorize = self.get_parameter('colorize').value
        self.color_start_mm = self.get_parameter('color_start_mm').value
        self.color_end_mm = self.get_parameter('color_end_mm').value
        self.compression_format = self.get_parameter('compression_format').value
        if self.max_depth_mm <= 0:
            raise ValueError('max_depth_mm must be greater than zero')
        if not 0 <= self.jpeg_quality <= 100:
            raise ValueError('jpeg_quality must be between 0 and 100')
        if self.compression_format not in ('jpeg', 'png'):
            raise ValueError('compression_format must be jpeg or png')
        self.color_map = (
            create_depth_colormap(self.color_start_mm, self.color_end_mm)
            if self.colorize else None
        )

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
        """Convert depth to a compressed grayscale or color visualization."""
        try:
            # Convert ROS Image to OpenCV (16-bit depth)
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='16UC1')

            if self.colorize:
                filtered_depth = cv2.medianBlur(cv_image, 5)
                display_image = self.color_map[filtered_depth]
                encoding = 'bgr8'
            else:
                display_image = cv2.convertScaleAbs(
                    cv_image,
                    alpha=255.0 / self.max_depth_mm
                )
                display_image = cv2.medianBlur(display_image, 5)
                encoding = 'mono8'
            display_image[cv_image == 0] = 0

            if self.compression_format == 'jpeg':
                extension = '.jpg'
                options = [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality]
            else:
                extension = '.png'
                options = [cv2.IMWRITE_PNG_COMPRESSION, 1]
            success, compressed = cv2.imencode(extension, display_image, options)
            if not success:
                self.get_logger().error(
                    f'Failed to encode depth image as {self.compression_format}'
                )
                return

            ros_image = CompressedImage()
            ros_image.header = msg.header
            ros_image.format = f'{encoding}; {self.compression_format} compressed {encoding}'
            ros_image.data = compressed.tobytes()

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
