from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Launch comb in an empty Gazebo Sim world; takes the comb_simple_world arguments."""
    share = FindPackageShare('comb_simulation')

    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([share, 'launch', 'comb_simple_world.launch.py'])
            ),
            launch_arguments={
                'world_path': PathJoinSubstitution([share, 'media', 'worlds', 'empty.sdf']),
                'world_name': 'empty',
            }.items(),
        ),
    ])
