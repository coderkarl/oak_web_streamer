"""Launch OAK driver + depth republisher for efficient RViz viewing over WiFi."""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from launch.actions import ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    pkg_share = FindPackageShare('oak_web_streamer').find('oak_web_streamer')
    oak_config = PathJoinSubstitution([pkg_share, 'config', 'oak_lowlatency.yaml'])
    
    input_topic = LaunchConfiguration('input_topic')
    output_topic = LaunchConfiguration('output_topic')
    max_depth_mm = LaunchConfiguration('max_depth_mm')

    return LaunchDescription([
        DeclareLaunchArgument('input_topic', default_value='/oak/stereo/image_raw'),
        DeclareLaunchArgument('output_topic', default_value='/oak/stereo/depth_gray'),
        DeclareLaunchArgument('max_depth_mm', default_value='5000'),
        # OAK-D driver
        Node(
            package='oak_device',
            executable='stereo_node',
            name='oak',
            output='screen',
            parameters=[oak_config],
        ),
        # Depth republisher: converts 16-bit to 8-bit grayscale
        ExecuteProcess(
            cmd=[
                'depth_republisher',
                '--ros-args',
                '-p', ['input_topic:=', input_topic],
                '-p', ['output_topic:=', output_topic],
                '-p', ['max_depth_mm:=', max_depth_mm],
            ],
            output='screen',
        ),
    ])
