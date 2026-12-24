import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    pkg_share = get_package_share_directory('oak_web_streamer')
    driver_share = get_package_share_directory('depthai_ros_driver_v3')

    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(driver_share, 'launch', 'driver.launch.py')
            ),
            launch_arguments={
                'params_file': os.path.join(pkg_share, 'config', 'oak_lowlatency.yaml'),
            }.items(),
        ),
    ])
