
"""Coordinate frontier exploration and return-to-start from the laptop."""

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import OccupancyGrid
from rclpy.node import Node

from communication import GoalStatus
from task_allocator import FrontierGoal, RouteEstimate, TaskAllocator
from tf2_ros import Buffer, TransformListener

class ExplorationCoordinator(Node):
    def __init__(self):
        super().__init__('exploration_coordinator')

        # Read active robots, measured starting poses, shared frame and help settings.
        self.active_robots = []  # List of active robot IDs
        self.starting_poses = {}  # Dictionary to store measured starting poses for each robot
        self.poses = {}  # Dictionary to store robot poses
        self.shared_map = None  # Latest fused occupancy grid
        self.help_enabled = False  # Flag to enable/disable help requests
        
        # Initialize frontier detection, allocation and metrics.
        self.frontier_goals = []  # List of detected frontier goals
        self.active_goals = {}  # Dictionary to store active goals for each robot
        self.route_estimates = {}  # Dictionary to store route estimates for each robot-goal pair
        self.metrics = None  # MetricsCollector instance for performance metrics

        # Subscribe to /shared_map and each robot goal_status and create goal publishers.
        self.goal_status_subs = {} # Dictionary to store goal status subscribers for each robot(#Communicaiton)
        self.subscriber = self.create_subscription(OccupancyGrid, "/shared_map", self.get_shared_map, 10)
        self.goal_pubs = {}  # Dictionary to store goal publishers for each robot(#Communicaiton)

        #Set up TF (meaning the transform buffer) and the periodic coordination timer.
        self.tf_buffer = Buffer() # Buffer for storing TF transforms
        self.tf_listener = TransformListener(self.tf_buffer, self)  # This sets up a listener to receive TF transforms and populate the buffer
        self.coordination_timer = self.create_timer(1.0, self.coordination_loop)  # Call coordination_loop every second                      
        
        # Initialize the task allocator and its reservation settings.
        self.task_allocator = TaskAllocator(minimum_gain_cells = 10,keep_goal_below_s = 15.0)                           
    
    def get_shared_map(self, msg: OccupancyGrid) -> None:
        """Cache the latest fused occupancy grid."""
        self.shared_map = msg

    def lookup_robot_pose(self, robot_id: str) -> PoseStamped:
        """Use TF to obtain the robot base pose in the shared map frame."""
        # Get the robot's position and orientation in the shared map frame.
        transform = self.tf_buffer.lookup_transform( 'shared_map', f'{robot_id}/base_link',rclpy.time.Time())
    
        # Store the robot's position and orientation in a PoseStamped message.
        pose = PoseStamped()
        pose.header = transform.header

        pos = transform.transform.translation
        pose.pose.position.x = pos.x
        pose.pose.position.y = pos.y
        pose.pose.position.z = pos.z
        pose.pose.orientation = transform.transform.rotation

        return pose
        
    def get_goal_status(self, robot_id: str, goal_id: str, status: GoalStatus) -> None:
        """Apply reached, blocked or canceled feedback to the matching active goal."""

        # Ignore feedback for goals that are no longer active.
        if self.active_goals.get(robot_id) != goal_id:
            return

        # Release completed, blocked or canceled goals.
        if status in (GoalStatus.REACHED, GoalStatus.CANCELED, GoalStatus.BLOCKED):
            self.task_allocator.release_reservation(robot_id, goal_id)
            self.active_goals[robot_id] = None   
             
    def publish_goal(self, robot_id: str, goal_id: str, shared_pose: PoseStamped) -> None:
        """Transform a shared-frame goal into the receiving robot's local map frame."""
       
        #Publish the local pose using its header stamp as the goal correlation ID.
        publisher = self.goal_pubs.get(robot_id) # find the correct pubisher 
        if publisher is None:
            return 
        local_pose = self.tf_buffer.transform(shared_pose,f'{robot_id}/map')  
        publisher.publish(local_pose)
        
    def estimate_candidate_routes(self, robot_ids: list[str], goals: list[FrontierGoal]) -> dict[tuple[str, str], RouteEstimate]:
        """Build the route table used for closest-frontier assignment and help."""

        if self.shared_map is None:
            return {}

        # Find the current poses of the robots.
        robot_poses = {}
        for robot_id in robot_ids:
            robot_pose = self.lookup_robot_pose(robot_id)
            if robot_pose is not None:
                robot_poses[robot_id] = robot_pose

        # Store the estimated routes for each robot and frontier.
        robot_goal_routes = {}

        for robot_id, robot_pose in robot_poses.items():
            for goal in goals:
                # TODO: Calculate the planned route from robot_pose to goal.position.
                # TODO: Skip frontiers that cannot be reached.
                # TODO: Store the RouteEstimate using (robot_id, goal.frontier_id).
                pass

        self.route_estimates.update(robot_goal_routes)

        return robot_goal_routes

    def evaluate_help_request(self, requesting_robot: str, offered_goal: FrontierGoal) -> None:
        """Evaluate branch B for the peer and commit an accepted reservation change."""
        if self.shared_map is None:
            return
        
        # Find robot B and A 
        robotB = next((robot_id for robot_id in self.active_robots if robot_id != requesting_robot),None)
        if robotB is None: 
            return 
        
        #Estimate B's route and coverage gain for the peer.
        robotB_pose = self.lookup_robot_pose(robotB)
        # TODO: Use the navigation planner to estimate robot B's route.
        robotB_route_estimate = None
        
        #Exclude cells visible from the requesting robot's reserved branch A.
        current_goalB = self.active_goals.get(robotB)

        # Calculate marginal coverage gain after excluding branch A's coverage.
        offered_gain_cells = 0  # TODO: Calculate offered frontier's marginal gain.
        current_routeB = self.route_estimates.get((robotB, current_goalB)) if current_goalB is not None else None
        current_gain_cells = 0  # TODO: Calculate current frontier's marginal gain.

        # Check whether robot B should accept the offered frontier.
        should_accept = self.task_allocator.should_accept_help(
            offered_route=robotB_route_estimate,
            offered_gain_cells=offered_gain_cells,
            current_route=current_routeB,
            current_gain_cells=current_gain_cells
        )

        # Compare against the peer's current goal and replace it only after commit.
        if should_accept:
            reservation_switched = self.task_allocator.switch_reservation(robotB, offered_goal)
            if reservation_switched:
                self.active_goals[robotB] = offered_goal.frontier_id
    
    def return_to_start(self) -> None:
        """Send each active robot to its own measured starting pose."""
        
        #Track return goals separately and finish when all active robots are home.
        for robot_id in self.active_robots:
            starting_pose = self.starting_poses.get(robot_id)
            if starting_pose is None:
                continue
            # TODO: Publish the starting pose as the robot's return goal.
    
    def coordination_loop(self) -> None:
        """Run one serialized update of the exploration policy."""
        # Wait for the fused grid and shared-frame poses, then refresh frontiers.
        if self.shared_map is None:
            return  # Wait for the fused occupancy grid
        
        # Find the current poses of the robots.
        for robot_id in self.active_robots:
            self.poses[robot_id] = self.lookup_robot_pose(robot_id)

        # Refresh frontier detection.
        # TODO: Detect frontiers using self.shared_map.

        # Release mapped or blocked goals and estimate route costs for available goals.
        # TODO: Check whether active frontiers are still valid using the updated map.

        # Assign nearest reachable frontiers and evaluate help offers when enabled.
        available_robots = [
            robot_id for robot_id in self.active_robots
            if self.active_goals.get(robot_id) is None
        ]

        robot_goal_routes = self.estimate_candidate_routes(available_robots, self.frontier_goals)

        assigned_goals = self.task_allocator.assign_targets(
            available_robots, self.frontier_goals, robot_goal_routes
        )

        for robot_id, goal in assigned_goals.items():
            self.active_goals[robot_id] = goal.frontier_id
            # TODO: Convert goal.position into a PoseStamped message and publish it.

        if self.help_enabled:
            # TODO: Get help requests and evaluate offered frontiers.
            pass

        # Record maps, trajectories and fixed-target experiment measurements.
        if self.metrics is not None:
            # TODO: Record coverage and distance traveled.
            pass

        # Return home when no reachable frontier or active exploration goal remains.
        if not self.frontier_goals and all(
            self.active_goals.get(robot_id) is None for robot_id in self.active_robots
        ):
            self.return_to_start()
        
def main(args=None):
    rclpy.init(args=args)
    node = ExplorationCoordinator()

    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
