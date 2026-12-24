from setuptools import setup, find_packages
from glob import glob
import os

package_name = 'oak_web_streamer'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('lib', package_name), []),
        (os.path.join('share', package_name, 'config'),
            glob(os.path.join('config', '*.yaml'))),
        (os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*.launch.py'))),
        (os.path.join('share', package_name, 'web', 'templates'),
            glob(os.path.join('web', 'templates', '*.html'))),
        (os.path.join('share', package_name, 'web', 'static', 'css'),
            glob(os.path.join('web', 'static', 'css', '*.css'))),
        (os.path.join('share', package_name, 'web', 'static', 'js'),
            glob(os.path.join('web', 'static', 'js', '*.js'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='karl',
    maintainer_email='21990134+coderkarl@users.noreply.github.com',
    description='MJPEG web streamer for OAK-D cameras on RPi5',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'oak_web_streamer = oak_web_streamer.main:main',
            'oak_web_streamer_ultra = oak_web_streamer.ultra_lowlatency:main',
            'depth_republisher = oak_web_streamer.depth_republisher:main',
        ],
    },
)
