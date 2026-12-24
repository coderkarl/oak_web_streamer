"""Launch OAK driver + depth republisher for efficient RViz viewing over WiFi."""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    pkg_share = FindPackageShare('oak_web_streamer').find('oak_web_streamer')
    oak_config = PathJoinSubstitution([pkg_share, 'config', 'oak_lowlatency.yaml'])
    
    input_topic = LaunchConfiguration('input_topic')
    output_topic = LaunchConfiguration('output_topic')
    max_depth_mm = LaunchConfiguration('max_depth_mm')
    jpeg_quality = LaunchConfiguration('jpeg_quality')
    colorize = LaunchConfiguration('colorize')
    color_start_mm = LaunchConfiguration('color_start_mm')
    color_end_mm = LaunchConfiguration('color_end_mm')
    compression_format = LaunchConfiguration('compression_format')

    return LaunchDescription([
        DeclareLaunchArgument('input_topic', default_value='/oak/stereo/image_raw'),
        DeclareLaunchArgument('output_topic', default_value='/oak/stereo/depth_gray/compressed'),
        DeclareLaunchArgument('max_depth_mm', default_value='5000'),
        DeclareLaunchArgument('jpeg_quality', default_value='75'),
        DeclareLaunchArgument('colorize', default_value='false'),
        DeclareLaunchArgument('color_start_mm', default_value='3000'),
        DeclareLaunchArgument('color_end_mm', default_value='10000'),
        DeclareLaunchArgument('compression_format', default_value='jpeg'),
        # OAK-D driver
        Node(
            package='oak_device',
            executable='stereo_node',
            name='oak',
            output='screen',
            parameters=[oak_config],
        ),
        Node(
            package='oak_web_streamer',
            executable='depth_republisher',
            parameters=[{
                'input_topic': input_topic,
                'output_topic': output_topic,
                'max_depth_mm': max_depth_mm,
                'jpeg_quality': jpeg_quality,
                'colorize': colorize,
                'color_start_mm': color_start_mm,
                'color_end_mm': color_end_mm,
                'compression_format': compression_format,
            }],
            output='screen',
        ),
    ])
