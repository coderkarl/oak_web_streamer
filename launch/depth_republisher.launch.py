"""Launch the depth republisher node."""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    input_topic = LaunchConfiguration('input_topic')
    output_topic = LaunchConfiguration('output_topic')
    max_depth_mm = LaunchConfiguration('max_depth_mm')
    jpeg_quality = LaunchConfiguration('jpeg_quality')

    return LaunchDescription([
        DeclareLaunchArgument('input_topic', default_value='/oak/stereo/image_raw'),
        DeclareLaunchArgument('output_topic', default_value='/oak/stereo/depth_gray/compressed'),
        DeclareLaunchArgument('max_depth_mm', default_value='5000'),
        DeclareLaunchArgument('jpeg_quality', default_value='75'),
        Node(
            package='oak_web_streamer',
            executable='depth_republisher',
            parameters=[{
                'input_topic': input_topic,
                'output_topic': output_topic,
                'max_depth_mm': max_depth_mm,
                'jpeg_quality': jpeg_quality,
            }],
            output='screen',
        ),
    ])
