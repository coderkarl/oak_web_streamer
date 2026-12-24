"""Launch the depth republisher node."""

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    input_topic = LaunchConfiguration('input_topic')
    output_topic = LaunchConfiguration('output_topic')
    max_depth_mm = LaunchConfiguration('max_depth_mm')

    return LaunchDescription([
        DeclareLaunchArgument('input_topic', default_value='/oak/stereo/image_raw'),
        DeclareLaunchArgument('output_topic', default_value='/oak/stereo/depth_gray'),
        DeclareLaunchArgument('max_depth_mm', default_value='5000'),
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
