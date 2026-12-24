# OAK-D Web Streamer - High Quality Configuration
# Optimized for good WiFi with higher bandwidth available
# Launch with: ros2 launch oak_web_streamer streamer_highquality.launch.py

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
                {'rgb_quality': 85},          # Higher JPEG quality
                {'depth_quality': 80},
                {'rgb_width': 1280},           # Higher resolution
                {'rgb_height': 720},
                {'depth_width': 640},
                {'depth_height': 480},
                {'enable_rgb': True},
                {'enable_depth': False},
            ],
            output='screen',
        ),
    ])
