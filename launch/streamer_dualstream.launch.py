# OAK-D Web Streamer - Dual Stream Configuration
# Shows both RGB and Depth streams for advanced applications
# Launch with: ros2 launch oak_web_streamer streamer_dualstream.launch.py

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
                {'rgb_quality': 75},          # Balanced quality
                {'depth_quality': 70},
                {'rgb_width': 640},
                {'rgb_height': 360},
                {'depth_width': 320},
                {'depth_height': 240},
                {'enable_rgb': True},
                {'enable_depth': True},        # Enable depth stream
            ],
            output='screen',
        ),
    ])
