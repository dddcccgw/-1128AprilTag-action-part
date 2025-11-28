from setuptools import setup
import os
from glob import glob

package_name = 'moveit_pose_subscriber'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ViperX Team',
    maintainer_email='gwchen24@gmail.com',
    description='MoveIt2 control interface - subscribes to pose topics',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'moveit_pose_subscriber = moveit_pose_subscriber.moveit_pose_subscriber:main',
            'test_pose_commands = moveit_pose_subscriber.test_pose_commands:main',
        ],
    },
)
