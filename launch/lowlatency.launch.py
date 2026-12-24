# OAK-D Web Streamer - Low Latency Configuration
# Launches both OAK driver and web streamer optimized for minimal latency
# Launch with: ros2 launch oak_web_streamer lowlatency.launch.py

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('oak_web_streamer')
    oak_config = os.path.join(pkg_share, 'config', 'oak_lowlatency.yaml')
    
    # Arguments
    web_port = LaunchConfiguration('web_port')
    rgb_quality = LaunchConfiguration('rgb_quality')
    frame_skip = LaunchConfiguration('frame_skip')

    return LaunchDescription([
        # Launch OAK-D driver with low latency config
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('depthai_ros_driver_v3'),
                    'launch',
                    'driver.launch.py'
                )
            ),
            launch_arguments={
                'params_file': oak_config,
            }.items(),
        ),
        
        # Launch web streamer
        DeclareLaunchArgument('web_port', default_value='5000'),
        DeclareLaunchArgument('rgb_quality', default_value='40'),
        DeclareLaunchArgument('frame_skip', default_value='0'),
        
        Node(
            package='oak_web_streamer',
            executable='oak_web_streamer',
            parameters=[{
                'rgb_topic': '/oak/rgb/image_raw',
                'depth_topic': '/oak/stereo/image_raw/compressedDepth',
                'web_host': '0.0.0.0',
                'web_port': web_port,
                'rgb_quality': rgb_quality,
                'depth_quality': 30,
                'rgb_width': 640,
                'rgb_height': 360,
                'depth_width': 160,
                'depth_height': 120,
                'enable_rgb': True,
                'enable_depth': True,
                'frame_skip': frame_skip,
            }],
            output='screen',
        ),
    ])
