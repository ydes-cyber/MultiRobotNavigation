"""Robot-local navigation from an assigned goal to controller waypoints."""

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid, Path
from rclpy.node import Node

from .communication import GoalStatus


class RobotNavigation(Node):
    def __init__(self):
        super().__init__('navigation')
        # TODO: Subscribe to local SLAM map and goal_pose and obtain the local pose from TF.
        # TODO: Publish waypoints and use controller progress or TF to report goal_status.

    def receive_map(self, msg: OccupancyGrid) -> None:
        """Update the local planning map."""
        pass

    def receive_goal(self, msg: PoseStamped) -> None:
        """Handle a new exploration or return-home destination."""
        # TODO: Use the pose header stamp as the goal ID and cancel any superseded plan.
        pass

    def plan_waypoints(self, goal: PoseStamped) -> Path:
        """Plan a traversable path from the current pose to the local goal."""
        # TODO: Use the local occupancy grid and report blocked if no route exists.
        pass

    def publish_goal_status(self, goal_id: str, status: GoalStatus) -> None:
        """Report the outcome to the coordinator with its goal correlation ID."""
        pass


def main(args=None):
    rclpy.init(args=args)
    node = RobotNavigation()

    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
