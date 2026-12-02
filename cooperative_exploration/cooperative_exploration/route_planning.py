"""Estimate reachability and travel cost for coordinator-side assignment."""

from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid

from .task_allocator import FrontierGoal, RouteEstimate


def estimate_route(
    grid: OccupancyGrid, robot_pose: PoseStamped, goal: FrontierGoal, nominal_speed_mps: float
) -> RouteEstimate | None:
    """Estimate path length and travel time through known traversable space."""
    # TODO: Plan on the shared grid with the robot footprint and map resolution.
    # TODO: Return None when the goal is unreachable.
    # TODO: Measure the planned route in meters and estimate travel time in seconds.
    pass
