from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')

    def include(pkg, name, args):
        return IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution(
                [FindPackageShare(pkg), 'launch', name])),
            launch_arguments=args.items())

    gazebo = include('fbot_gazebo', 'gazebo.launch.py', {'use_sim_time': use_sim_time})
    vo = include('fbot_visual_odometry', 'vo.launch.py', {'use_sim_time': use_sim_time})

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        gazebo, vo])