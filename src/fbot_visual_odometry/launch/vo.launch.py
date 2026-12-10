from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')

    vo = Node(
        package='rtabmap_odom', executable='rgbd_odometry',
        name='rgbd_odometry', output='screen',
        parameters=[{
            'frame_id': 'base_footprint',
            'odom_frame_id': 'odom',
            'publish_tf': True,
            'approx_sync': True,
            'approx_sync_max_interval': 0.02,
            'wait_for_transform': 0.2,
            'use_sim_time': use_sim_time,
            'Reg/Force3DoF': 'true',
        }],
        remappings=[
            ('rgb/image', '/camera/image'),
            ('depth/image', '/camera/depth_image'),
            ('rgb/camera_info', '/camera/camera_info'),
            ('odom', '/vo/odom'),
        ])

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        vo,
    ])