# OAK-D Web Streamer - Low Bandwidth Configuration
# Optimized for limited WiFi (< 1 Mbps target)
# Launch with: ros2 launch oak_web_streamer streamer_lowbandwidth.launch.py

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    rgb_topic = LaunchConfiguration('rgb_topic')
    depth_topic = LaunchConfiguration('depth_topic')
    web_host = LaunchConfiguration('web_host')
    web_port = LaunchConfiguration('web_port')
    rgb_quality = LaunchConfiguration('rgb_quality')
    depth_quality = LaunchConfiguration('depth_quality')
    rgb_width = LaunchConfiguration('rgb_width')
    rgb_height = LaunchConfiguration('rgb_height')
    depth_width = LaunchConfiguration('depth_width')
    depth_height = LaunchConfiguration('depth_height')
    enable_rgb = LaunchConfiguration('enable_rgb')
    enable_depth = LaunchConfiguration('enable_depth')
    frame_skip = LaunchConfiguration('frame_skip')

    return LaunchDescription([
        DeclareLaunchArgument('rgb_topic', default_value='/oak/rgb/image_raw'),
        DeclareLaunchArgument('depth_topic', default_value='/oak/stereo/image_raw/compressedDepth'),
        DeclareLaunchArgument('web_host', default_value='0.0.0.0'),
        DeclareLaunchArgument('web_port', default_value='5000'),
        DeclareLaunchArgument('rgb_quality', default_value='30'),
        DeclareLaunchArgument('depth_quality', default_value='30'),
        DeclareLaunchArgument('rgb_width', default_value='320'),
        DeclareLaunchArgument('rgb_height', default_value='180'),
        DeclareLaunchArgument('depth_width', default_value='160'),
        DeclareLaunchArgument('depth_height', default_value='120'),
        DeclareLaunchArgument('enable_rgb', default_value='true'),
        DeclareLaunchArgument('enable_depth', default_value='false'),
        DeclareLaunchArgument('frame_skip', default_value='5'),
        ExecuteProcess(
            cmd=[
                'oak_web_streamer',
                '--ros-args',
                '-p', ['rgb_topic:=', rgb_topic],
                '-p', ['depth_topic:=', depth_topic],
                '-p', ['web_host:=', web_host],
                '-p', ['web_port:=', web_port],
                '-p', ['rgb_quality:=', rgb_quality],
                '-p', ['depth_quality:=', depth_quality],
                '-p', ['rgb_width:=', rgb_width],
                '-p', ['rgb_height:=', rgb_height],
                '-p', ['depth_width:=', depth_width],
                '-p', ['depth_height:=', depth_height],
                '-p', ['enable_rgb:=', enable_rgb],
                '-p', ['enable_depth:=', enable_depth],
                '-p', ['frame_skip:=', frame_skip],
            ],
            output='screen',
        ),
    ])
