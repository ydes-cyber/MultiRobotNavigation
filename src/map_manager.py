"""Maintain and publish shared exploration map."""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import OccupancyGrid


class MapManager(Node):
    def __init__(self):
        super().__init__('map_manager')

        # TODO: Subscribe to robot 1 map.
        # TODO: Subscribe to robot 2 map.
        # TODO: Publish /shared_map and configure TF and the active robot list.
        # TODO: Initialize map storage.

    def receive_robot1_map(self, msg: OccupancyGrid) -> None:
        """Receive map update from robot 1."""
        # TODO: Store robot 1 map.
        pass

    def receive_robot2_map(self, msg: OccupancyGrid) -> None:
        """Receive map update from robot 2."""
        # TODO: Store robot 2 map.
        pass

    def validate_map(self, msg: OccupancyGrid) -> bool:
        """Check whether incoming map data is valid."""
        # TODO: Validate dimensions and resolution.
        pass

    def project_local_map(
        self, msg: OccupancyGrid, local_to_shared: TransformStamped
    ) -> OccupancyGrid:
        """Project a local map onto the shared grid using the TF alignment."""
        # TODO: Initialize alignment from measured start poses and account for grid origins.
        pass

    def merge_maps(self) -> OccupancyGrid:
        """Merge map observations into a shared occupancy grid."""
        # TODO: Align map coordinate frames.
        # TODO: Keep known observations when the other map cell is unknown.
        # TODO: Let occupied observations win free/occupied conflicts.
        pass

    def publish_shared_map(self) -> None:
        """Publish the updated shared map."""
        # TODO: Publish merged occupancy grid.
        pass


def main(args=None):
    rclpy.init(args=args)
    node = MapManager()

    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
