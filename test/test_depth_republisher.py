import unittest
from unittest.mock import Mock, patch

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from sensor_msgs.msg import CompressedImage

from oak_web_streamer.depth_republisher import DepthRepublisher, create_depth_colormap


class TestDepthRepublisher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = DepthRepublisher()
        self.publisher = Mock()
        self.node.publisher = self.publisher

    def tearDown(self):
        self.node.destroy_node()

    def test_publishes_scaled_grayscale_jpeg_with_header(self):
        depth = np.tile(np.repeat([0, 2500, 5000, 6000], 24), (24, 1))
        msg = CvBridge().cv2_to_imgmsg(depth.astype(np.uint16), encoding='16UC1')
        msg.header.frame_id = 'oak_depth'
        msg.header.stamp.sec = 123

        self.node.depth_callback(msg)

        published = self.publisher.publish.call_args.args[0]
        self.assertIsInstance(published, CompressedImage)
        self.assertEqual(published.header, msg.header)
        self.assertEqual(published.format, 'mono8; jpeg compressed mono8')
        image = cv2.imdecode(np.frombuffer(published.data, np.uint8), cv2.IMREAD_UNCHANGED)
        self.assertEqual(image.shape, depth.shape)
        for column, expected in zip((12, 36, 60, 84), (0, 128, 255, 255)):
            self.assertLessEqual(abs(int(image[12, column]) - expected), 3)

    def test_failed_jpeg_encoding_does_not_publish(self):
        msg = CvBridge().cv2_to_imgmsg(np.zeros((8, 8), np.uint16), encoding='16UC1')
        with patch('oak_web_streamer.depth_republisher.cv2.imencode', return_value=(False, None)):
            self.node.depth_callback(msg)
        self.publisher.publish.assert_not_called()

    def test_color_palette_transition_clamping_and_invalid_pixels(self):
        self.node.colorize = True
        self.node.color_map = create_depth_colormap()
        self.node.compression_format = 'png'
        values = [
            0, 1500, 2750, 3000, 3250, 4375, 4938, 5500,
            6625, 7750, 8875, 10000, 12000,
        ]
        depth = np.tile(np.repeat(values, 24), (24, 1)).astype(np.uint16)
        depth[12, 36] = 0
        msg = CvBridge().cv2_to_imgmsg(depth, encoding='16UC1')
        msg.header.frame_id = 'depth'

        self.node.depth_callback(msg)

        published = self.publisher.publish.call_args.args[0]
        self.assertEqual(published.header, msg.header)
        self.assertEqual(published.format, 'bgr8; png compressed bgr8')
        image = cv2.imdecode(np.frombuffer(published.data, np.uint8), cv2.IMREAD_UNCHANGED)
        self.assertEqual(image.shape, (24, 24 * len(values), 3))
        expected = [
            (0, 0, 0), (128, 128, 128), (234, 234, 234), (128, 128, 255),
            (0, 0, 255), (0, 128, 255), (0, 192, 255), (0, 255, 255),
            (0, 255, 0), (255, 0, 0), (128, 0, 128),
            (192, 128, 255), (192, 128, 255),
        ]
        for index, pixel in enumerate(expected):
            np.testing.assert_array_equal(image[6, index * 24 + 12], pixel)
        np.testing.assert_array_equal(image[12, 36], (0, 0, 0))

    def test_png_grayscale_preserves_isolated_invalid_pixel(self):
        self.node.compression_format = 'png'
        depth = np.full((16, 16), 2500, np.uint16)
        depth[8, 8] = 0
        msg = CvBridge().cv2_to_imgmsg(depth, encoding='16UC1')

        self.node.depth_callback(msg)

        published = self.publisher.publish.call_args.args[0]
        self.assertEqual(published.format, 'mono8; png compressed mono8')
        image = cv2.imdecode(np.frombuffer(published.data, np.uint8), cv2.IMREAD_UNCHANGED)
        self.assertEqual(image[8, 8], 0)
        self.assertEqual(image[8, 9], 128)

    def test_custom_color_range(self):
        self.node.colorize = True
        self.node.color_map = create_depth_colormap(2000, 6000)
        self.node.compression_format = 'png'
        values = [1000, 1750, 2000, 2250, 2875, 3500, 4125, 4750, 5375, 6000, 8000]
        depth = np.tile(np.repeat(values, 24), (24, 1)).astype(np.uint16)
        msg = CvBridge().cv2_to_imgmsg(depth, encoding='16UC1')

        self.node.depth_callback(msg)

        published = self.publisher.publish.call_args.args[0]
        image = cv2.imdecode(np.frombuffer(published.data, np.uint8), cv2.IMREAD_UNCHANGED)
        expected = [
            (128, 128, 128), (223, 223, 223), (128, 128, 255), (0, 0, 255),
            (0, 128, 255), (0, 255, 255), (0, 255, 0), (255, 0, 0),
            (128, 0, 128), (192, 128, 255), (192, 128, 255),
        ]
        for index, pixel in enumerate(expected):
            np.testing.assert_array_equal(image[12, index * 24 + 12], pixel)

    def test_invalid_color_ranges_are_rejected(self):
        for start, end in [(250, 6000), (2000, 2250), (6000, 2000), (3000, 65536)]:
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                create_depth_colormap(start, end)

    def test_color_jpeg_has_bgr_transport_format(self):
        self.node.colorize = True
        self.node.color_map = create_depth_colormap()
        msg = CvBridge().cv2_to_imgmsg(np.full((16, 16), 3250, np.uint16), encoding='16UC1')

        self.node.depth_callback(msg)

        published = self.publisher.publish.call_args.args[0]
        self.assertEqual(published.format, 'bgr8; jpeg compressed bgr8')
        image = cv2.imdecode(np.frombuffer(published.data, np.uint8), cv2.IMREAD_UNCHANGED)
        self.assertGreater(int(image[8, 8, 2]), 240)
        self.assertLess(int(image[8, 8, 0]), 10)
        self.assertLess(int(image[8, 8, 1]), 10)


if __name__ == '__main__':
    unittest.main()
