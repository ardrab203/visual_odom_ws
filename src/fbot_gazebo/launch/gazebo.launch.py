from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler


def generate_launch_description():
    desc = FindPackageShare('fbot_description')
    gz = FindPackageShare('fbot_gazebo')
    resource_path = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH', PathJoinSubstitution([gz, 'models']))

    use_sim_time = LaunchConfiguration('use_sim_time')
    world = LaunchConfiguration('world')
    use_mesh = LaunchConfiguration('use_mesh')

    xacro_file = PathJoinSubstitution([desc, 'urdf', 'robots', 'fbot.urdf.xacro'])
    controllers = PathJoinSubstitution([gz, 'config', 'controllers.yaml'])
    bridge_cfg = PathJoinSubstitution([gz, 'config', 'ros_gz_bridge.yaml'])

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file,
                 ' controllers_file:=', controllers,
                 ' use_mesh:=', use_mesh]),
        value_type=str)

    args = [
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('world', default_value=PathJoinSubstitution([gz, 'worlds', 'fbot.world'])),
        DeclareLaunchArgument('use_mesh', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.05'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
    ]

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution(
            [FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])),
        launch_arguments={'gz_args': ['-r ', world]}.items())

    rsp = Node(package='robot_state_publisher', executable='robot_state_publisher',
               parameters=[{'robot_description': robot_description,
                            'use_sim_time': use_sim_time}])

    spawn = Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-topic', 'robot_description', '-name', 'fbot',
                            '-x', LaunchConfiguration('x'), '-y', LaunchConfiguration('y'),
                            '-z', LaunchConfiguration('z'), '-Y', LaunchConfiguration('yaw')])

    bridge = Node(package='ros_gz_bridge', executable='parameter_bridge',
                  parameters=[{'config_file': bridge_cfg, 'use_sim_time': use_sim_time}])

    jsb = Node(package='controller_manager', executable='spawner',
               arguments=['joint_state_broadcaster'])
    ddc = Node(package='controller_manager', executable='spawner',
               arguments=['diff_drive_controller', '--controller-ros-args',
                          '-r /diff_drive_controller/cmd_vel:=/cmd_vel'])

    after_spawn = RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=[jsb]))
    after_jsb = RegisterEventHandler(OnProcessExit(target_action=jsb, on_exit=[ddc]))

    return LaunchDescription(args + [resource_path, gz_sim, rsp, spawn, bridge, after_spawn, after_jsb])