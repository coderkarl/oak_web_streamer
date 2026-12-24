import unittest
from unittest.mock import Mock, patch

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from sensor_msgs.msg import CompressedImage

from oak_web_streamer.depth_republisher import DepthRepublisher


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


if __name__ == '__main__':
    unittest.main()
