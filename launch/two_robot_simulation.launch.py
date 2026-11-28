"""Launch local node scaffolds for two robots and a coordinator."""

from launch import LaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    config_dir = PathJoinSubstitution([FindPackageShare('cooperative_exploration'), 'config'])

    robot1 = Node(
        package='cooperative_exploration',
        executable='robot_controller',
        namespace='robot1',
        name='robot_controller',
        output='screen',
        parameters=[PathJoinSubstitution([config_dir, 'robot1.yaml'])]
    )

    robot2 = Node(
        package='cooperative_exploration',
        executable='robot_controller',
        namespace='robot2',
        name='robot_controller',
        output='screen',
        parameters=[PathJoinSubstitution([config_dir, 'robot2.yaml'])]
    )

    navigation_nodes = [
        Node(
            package='cooperative_exploration',
            executable='navigation',
            namespace=robot_id,
            output='screen',
        )
        for robot_id in ('robot1', 'robot2')
    ]

    map_manager = Node(
        package='cooperative_exploration',
        executable='map_manager',
        output='screen'
    )

    coordinator = Node(
        package='cooperative_exploration',
        executable='exploration_coordinator',
        output='screen'
    )

    return LaunchDescription([
        robot1,
        robot2,
        *navigation_nodes,
        map_manager,
        coordinator
    ])
