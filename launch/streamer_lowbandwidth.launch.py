# OAK-D Web Streamer - Low Bandwidth Configuration
# Optimized for limited WiFi (< 1 Mbps target)
# Launch with: ros2 launch oak_web_streamer streamer_lowbandwidth.launch.py

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='oak_web_streamer',
            executable='oak_web_streamer',
            name='oak_web_streamer_node',
            parameters=[
                {'rgb_topic': '/oak/rgb/image_raw'},
                {'depth_topic': '/oak/stereo/image_raw'},
                {'web_host': '0.0.0.0'},
                {'web_port': 5000},
                {'rgb_quality': 60},          # Lower JPEG quality
                {'depth_quality': 50},
                {'rgb_width': 320},            # Smaller resolution
                {'rgb_height': 180},
                {'depth_width': 160},
                {'depth_height': 120},
                {'enable_rgb': True},
                {'enable_depth': False},
            ],
            output='screen',
        ),
    ])
