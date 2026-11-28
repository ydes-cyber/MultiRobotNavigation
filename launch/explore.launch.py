"""Launch the laptop-side exploration nodes for the physical MBot setup."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    active_robots = ParameterValue(LaunchConfiguration('active_robots'), value_type=str)
    shared_frame = LaunchConfiguration('shared_frame')

    return LaunchDescription([
        DeclareLaunchArgument('active_robots', default_value='robot1,robot2'),
        DeclareLaunchArgument('shared_frame', default_value='shared_map'),
        DeclareLaunchArgument('help_enabled', default_value='false'),
        DeclareLaunchArgument('params_file', description='YAML with measured start poses'),
        Node(
            package='cooperative_exploration',
            executable='map_manager',
            output='screen',
            parameters=[
                LaunchConfiguration('params_file'),
                {'active_robots': active_robots, 'shared_frame': shared_frame},
            ],
        ),
        Node(
            package='cooperative_exploration',
            executable='explorer',
            output='screen',
            parameters=[
                LaunchConfiguration('params_file'),
                {
                    'active_robots': active_robots,
                    'shared_frame': shared_frame,
                    'help_enabled': ParameterValue(
                        LaunchConfiguration('help_enabled'), value_type=bool
                    ),
                },
            ],
        ),
    ])
