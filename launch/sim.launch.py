"""Comb in Gazebo with the same controllers as on the robot.

With can_interface:=vcan0 the commands go through CAN and the simulated IO board, as on the
robot. Without it, ros2_control moves the wheels directly.
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import (
    EnvironmentVariable, LaunchConfiguration, PathJoinSubstitution, PythonExpression)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

# Motors 1 to 4 of the IO board.
WHEEL_JOINTS = [
    'wheel_axis_front_left_to_wheel_front_left',
    'wheel_axis_front_right_to_wheel_front_right',
    'wheel_axis_back_left_to_wheel_back_left',
    'wheel_axis_back_right_to_wheel_back_right',
]


def generate_launch_description():
    share = FindPackageShare('comb_simulation')
    worlds = FindPackageShare('sbrobotics_worlds')
    world = LaunchConfiguration('world')
    world_file = PathJoinSubstitution([worlds, 'worlds', [world, '.sdf']])
    gazebo = PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])

    can_interface = LaunchConfiguration('can_interface')
    over_can = PythonExpression(["'", can_interface, "' != ''"])

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='simple',
                              description='World of sbrobotics_worlds: simple, room or empty'),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='false', description='Also open RViz'),
        DeclareLaunchArgument('can_interface', default_value='',
                              description='For example vcan0: drive through the simulated IO board'),
        DeclareLaunchArgument('ekf', default_value='false',
                              description='Combine wheel odometry and IMU'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.25'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        # Lets Gazebo find the meshes behind package:// paths.
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', [
            PathJoinSubstitution([FindPackageShare('comb_description'), '..']), os.pathsep,
            EnvironmentVariable('GZ_SIM_RESOURCE_PATH', default_value=''),
        ]),
        SetEnvironmentVariable('GZ_SIM_SERVER_CONFIG_PATH',
                               PathJoinSubstitution([worlds, 'config', 'server.config'])),
        IncludeLaunchDescription(gazebo, condition=IfCondition(LaunchConfiguration('gui')),
                                 launch_arguments={'gz_args': ['-r ', world_file]}.items()),
        IncludeLaunchDescription(gazebo, condition=UnlessCondition(LaunchConfiguration('gui')),
                                 launch_arguments={'gz_args': ['-r -s ', world_file]}.items()),
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('comb_description'), 'launch', 'description.launch.py']),
            launch_arguments={
                'xacro_file': PathJoinSubstitution([share, 'urdf', 'robot_gz.urdf.xacro']),
                'hardware_plugin': PythonExpression([
                    "'sbrobotics_control/IoBoardSystem' if ", over_can,
                    " else 'gz_ros2_control/GazeboSimSystem'"]),
                'can_interface': can_interface,
                'use_sim_time': 'true',
            }.items(),
        ),
        Node(
            package='ros_gz_sim',
            executable='create',
            output='screen',
            arguments=['-world', world, '-topic', 'robot_description', '-name', 'comb_robot',
                       '-x', LaunchConfiguration('x'), '-y', LaunchConfiguration('y'),
                       '-z', LaunchConfiguration('z'), '-Y', LaunchConfiguration('yaw')],
        ),
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            name='comb_sensor_bridge',
            output='screen',
            parameters=[{'config_file': PathJoinSubstitution([share, 'config', 'sensor_bridge.yaml'])}],
        ),
        Node(
            package='sbrobotics_simulated_io_board',
            executable='simulated_board',
            output='screen',
            condition=IfCondition(over_can),
            arguments=[can_interface, 'comb_robot', *WHEEL_JOINTS],
        ),
        # Without CAN, the controller manager runs inside Gazebo.
        Node(
            package='controller_manager',
            executable='ros2_control_node',
            output='screen',
            condition=IfCondition(over_can),
            parameters=[{'update_rate': 100, 'use_sim_time': True}],
            remappings=[('~/robot_description', '/robot_description')],
        ),
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('comb_controllers'), 'launch', 'controllers.launch.py']),
            launch_arguments={
                'overrides': PathJoinSubstitution([share, 'config', 'sim_overrides.yaml']),
                'ekf': LaunchConfiguration('ekf'),
                'use_sim_time': 'true',
            }.items(),
        ),
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('comb_viz'), 'launch', 'view_robot.launch.py']),
            condition=IfCondition(LaunchConfiguration('rviz')),
            launch_arguments={'use_sim_time': 'true', 'fixed_frame': 'odom'}.items(),
        ),
    ])
