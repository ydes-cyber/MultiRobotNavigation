"""Coordinator-side closest-frontier assignment and optional help requests."""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


Target = Tuple[float, float]  # Meters in the shared map frame.


@dataclass(frozen=True)
class FrontierGoal:
    frontier_id: str
    position: Target


@dataclass(frozen=True)
class RouteEstimate:
    length_m: float
    travel_time_s: float


class TaskAllocator:
    def __init__(self, minimum_gain_cells: int, keep_goal_below_s: float):
        # TODO: Store thresholds and the authoritative robot-to-frontier reservations.
        pass

    def assign_targets(
        self,
        available_robots: List[str],
        goals: List[FrontierGoal],
        routes: Dict[Tuple[str, str], RouteEstimate],
    ) -> Dict[str, FrontierGoal]:
        """Reserve the nearest reachable unreserved frontier for each idle robot."""
        # TODO: Treat missing robot/frontier routes as unreachable.
        # TODO: Rank by planned path length and use a deterministic tie-break.
        # TODO: Reserve each selection before choosing the next robot's goal.
        pass

    def propose_help(
        self,
        requesting_robot: str,
        candidate_goals: List[FrontierGoal],
        marginal_gain_by_frontier: Dict[str, int],
    ) -> Optional[FrontierGoal]:
        """Keep branch A reserved and offer a distinct unreserved branch B."""
        # TODO: Offer B only when it adds useful coverage beyond branch A.
        # TODO: Leave B unreserved until the receiving robot accepts.
        pass

    def should_accept_help(
        self,
        offered_route: Optional[RouteEstimate],
        offered_gain_cells: int,
        current_route: Optional[RouteEstimate],
        current_gain_cells: int,
    ) -> bool:
        """Decide whether an idle or busy robot should explore branch B."""
        # TODO: Reject B if unreachable or below the minimum gain for an idle robot.
        # TODO: Keep a valid current goal when remaining travel time is below the threshold.
        # TODO: Otherwise compare the marginal value of switching and finishing.
        # TODO: Treat an invalid current goal as released before evaluating the offer.
        pass

    def switch_reservation(self, robot_id: str, goal: FrontierGoal) -> bool:
        """Reserve B and release the old goal in one coordinator update."""
        # TODO: Recheck availability at commit time and preserve the old goal if B is claimed.
        pass

    def release_reservation(self, robot_id: str, frontier_id: str) -> None:
        """Release the matching reservation after completion or invalidation."""
        # TODO: Keep any newer reservation for this robot intact.
        pass
