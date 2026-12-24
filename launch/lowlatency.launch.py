# OAK-D Web Streamer - Low Latency Configuration
# Launches both OAK driver and web streamer optimized for minimal latency
# Launch with: ros2 launch oak_web_streamer lowlatency.launch.py

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, ExecuteProcess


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
        
        ExecuteProcess(
            cmd=[
                'oak_web_streamer',
                '--ros-args',
                '-p', 'rgb_topic:=/oak/rgb/image_raw',
                '-p', 'depth_topic:=/oak/stereo/image_raw/compressedDepth',
                '-p', 'web_host:=0.0.0.0',
                '-p', ['web_port:=', web_port],
                '-p', ['rgb_quality:=', rgb_quality],
                '-p', 'depth_quality:=30',
                '-p', 'rgb_width:=640',
                '-p', 'rgb_height:=360',
                '-p', 'depth_width:=160',
                '-p', 'depth_height:=120',
                '-p', 'enable_rgb:=true',
                '-p', 'enable_depth:=true',
                '-p', ['frame_skip:=', frame_skip],
            ],
            output='screen',
        ),
    ])
