"""
Main ROS2 node for OAK-D web streamer
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from .image_streamer import ImageStreamer
from .web_server import WebServer


class OakWebStreamerNode(Node):
    """ROS2 node that streams OAK-D camera images over MJPEG"""
    
    def __init__(self):
        super().__init__('oak_web_streamer')
        
        # Declare parameters
        self.declare_parameter('rgb_topic', '/oak/rgb/image_raw')
        self.declare_parameter('depth_topic', '/oak/stereo/image_raw/compressedDepth')
        self.declare_parameter('web_host', '0.0.0.0')
        self.declare_parameter('web_port', 5000)
        self.declare_parameter('rgb_quality', 75)
        self.declare_parameter('depth_quality', 70)
        self.declare_parameter('rgb_width', 640)
        self.declare_parameter('rgb_height', 360)
        self.declare_parameter('depth_width', 320)
        self.declare_parameter('depth_height', 240)
        self.declare_parameter('enable_rgb', True)
        self.declare_parameter('enable_depth', False)
        self.declare_parameter('frame_skip', 0)  # Skip N frames to reduce latency
        
        # Get parameters
        self.rgb_topic = self.get_parameter('rgb_topic').value
        self.depth_topic = self.get_parameter('depth_topic').value
        self.web_host = self.get_parameter('web_host').value
        self.web_port = self.get_parameter('web_port').value
        self.enable_rgb = self.get_parameter('enable_rgb').value
        self.enable_depth = self.get_parameter('enable_depth').value
        self.frame_skip = self.get_parameter('frame_skip').value
        
        self.get_logger().info(f"RGB topic: {self.rgb_topic}")
        self.get_logger().info(f"Depth topic: {self.depth_topic}")
        self.get_logger().info(f"Frame skip: {self.frame_skip}")
        self.get_logger().info(f"Web server: {self.web_host}:{self.web_port}")
        
        # Initialize image streamer
        self.image_streamer = ImageStreamer(self.get_logger())
        self.image_streamer.rgb_quality = self.get_parameter('rgb_quality').value
        self.image_streamer.depth_quality = self.get_parameter('depth_quality').value
        self.image_streamer.rgb_target_width = self.get_parameter('rgb_width').value
        self.image_streamer.rgb_target_height = self.get_parameter('rgb_height').value
        self.image_streamer.depth_target_width = self.get_parameter('depth_width').value
        self.image_streamer.depth_target_height = self.get_parameter('depth_height').value
        self.image_streamer.set_frame_skip(self.frame_skip)
        
        # Setup subscriptions
        self._subscriptions = []
        if self.enable_rgb:
            sub_rgb = self.create_subscription(
                Image,
                self.rgb_topic,
                self.image_streamer.rgb_callback,
                10
            )
            self._subscriptions.append(sub_rgb)
            self.get_logger().info(f"Subscribed to RGB topic: {self.rgb_topic}")
        
        if self.enable_depth:
            # Use CompressedImage for compressedDepth topics, Image for raw
            if 'compressed' in self.depth_topic.lower():
                sub_depth = self.create_subscription(
                    CompressedImage,
                    self.depth_topic,
                    self.image_streamer.depth_callback,
                    10
                )
            else:
                sub_depth = self.create_subscription(
                    Image,
                    self.depth_topic,
                    self.image_streamer.depth_callback,
                    10
                )
            self._subscriptions.append(sub_depth)
            self.get_logger().info(f"Subscribed to depth topic: {self.depth_topic}")
        
        # Initialize and start web server
        self.web_server = WebServer(
            self.get_logger(),
            host=self.web_host,
            port=self.web_port
        )
        
        self.web_server.set_frame_getters(
            rgb_getter=self.image_streamer.get_rgb_jpeg,
            depth_getter=self.image_streamer.get_depth_jpeg,
            stats_getter=self.image_streamer.get_stats,
            config_getter=self._get_config
        )
        
        self.web_server.start()
        
        # Setup stats timer
        self.create_timer(5.0, self._log_stats)
        
        self.get_logger().info("OAK web streamer node initialized")
    
    def _get_config(self):
        """Return current configuration as dict for web UI"""
        return {
            'rgb_quality': self.image_streamer.rgb_quality,
            'depth_quality': self.image_streamer.depth_quality,
            'rgb_width': self.image_streamer.rgb_target_width,
            'rgb_height': self.image_streamer.rgb_target_height,
            'depth_width': self.image_streamer.depth_target_width,
            'depth_height': self.image_streamer.depth_target_height,
            'enable_rgb': self.enable_rgb,
            'enable_depth': self.enable_depth,
            'frame_skip': self.frame_skip,
        }
    
    def _log_stats(self):
        """Log statistics periodically"""
        stats = self.image_streamer.get_stats()
        self.get_logger().info(f"Stats: RGB frames={stats['rgb_frames']}, "
                               f"Depth frames={stats['depth_frames']}, "
                               f"Has RGB={stats['has_rgb']}, "
                               f"Has Depth={stats['has_depth']}")


def main(args=None):
    rclpy.init(args=args)
    node = OakWebStreamerNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        node.get_logger().error(f"Error: {e}")
    finally:
        try:
            node.web_server.stop()
        except Exception as e:
            node.get_logger().error(f"Error stopping web server: {e}")
        
        try:
            node.destroy_node()
        except Exception as e:
            node.get_logger().error(f"Error destroying node: {e}")
        
        rclpy.shutdown()


if __name__ == '__main__':
    main()
