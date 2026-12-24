# Ultra-low-latency OAK-D FPV Streamer
# Aggressive optimizations for minimal latency on constrained hardware (RPi5)
# Launch with: ros2 launch oak_web_streamer ultra_lowlatency.launch.py

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_share = get_package_share_directory('oak_web_streamer')
    oak_config = os.path.join(pkg_share, 'config', 'oak_lowlatency.yaml')
    
    # Arguments
    web_port = LaunchConfiguration('web_port')
    rgb_quality = LaunchConfiguration('rgb_quality')
    rgb_width = LaunchConfiguration('rgb_width')
    rgb_height = LaunchConfiguration('rgb_height')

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
        
        # Launch ultra-low-latency streamer
        DeclareLaunchArgument('web_port', default_value='5000'),
        DeclareLaunchArgument('rgb_quality', default_value='20'),
        DeclareLaunchArgument('rgb_width', default_value='160'),
        DeclareLaunchArgument('rgb_height', default_value='90'),
        
        ExecuteProcess(
            cmd=[
                'oak_web_streamer_ultra',
                '--ros-args',
                '-p', 'rgb_topic:=/oak/rgb/image_raw',
                '-p', ['web_port:=', web_port],
                '-p', ['rgb_quality:=', rgb_quality],
                '-p', ['rgb_width:=', rgb_width],
                '-p', ['rgb_height:=', rgb_height],
            ],
            output='screen',
        ),
    ])
