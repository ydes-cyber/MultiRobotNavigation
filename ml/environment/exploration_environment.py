"""Define the offline environment contract for learned exploration."""

from typing import Dict, List, Optional, Tuple


class CooperativeExplorationEnv:
    def __init__(self, config: Dict):
        """Initialize the exploration environment."""
        # TODO: Store environment configuration.
        self.environment = config
        
        # TODO: Initialize robot states, map, and episode data.
        self.robot_states = {}
        self.map = None 
        self.exploration_targets =[]
        self.assigned_frontiers = {}
        self.data = []
        self.help_request ={}
        self.explored = 0.0
        self.travel_cost = 0.0
        self.previous_explored = 0.0
        self.coverage_target = 0.95 
        self.travel_cost_threshold = 10

    def reset(self, seed: Optional[int] = None) -> Dict:
        """Reset the environment and return the initial observation."""
        # Reset the map and robot positions.
        self.robot_states = {}
        #Initialize assigned areas and targets.
        self.exploration_targets =[]
        self.assigned_frontiers = {}
        self.data = []
        self.explored = 0.0
        self.travel_cost = 0.0
        self.previous_explored = 0.0
        self.help_request = {}
        #Return the initial observation.
        return self.get_observation()
    
    def is_reachable(self, robot_id: int, frontier_id: int) -> bool:
        """Check whether a robot can reach a frontier."""
        # Check that the robot and frontier exist.
        if robot_id not in self.robot_states:
            return False
        if frontier_id not in self.exploration_targets:
            return False

        # Check that the map is available.
        if self.map is None:
            return False

        # Check that the frontier is not occupied.
        x, y = frontier_id
        if y < 0 or y >= len(self.map):
            return False
        if x < 0 or x >= len(self.map[y]):
            return False
    
        if self.map[y][x] == 100:
            return False

        return True

    def get_observation(self) -> Dict:
        """Build the observation used by the learned policy."""
        #Include occupancy grid, robot poses, frontiers,
        grid = self.map
        robot_poses = self.robot_states 
        targets = self.exploration_targets
        frontiers = self.assigned_frontiers
        # current reservations, and optional help-request state.
        help_request = self.help_request
        return {"grid": grid,"robot_poses": robot_poses,"assigned_frontiers": frontiers, "exploration_targets": targets, "help_request": help_request}

    def get_valid_actions(self) -> List:
        """Return the frontier choices currently available to the policy."""
        targets = self.exploration_targets
        #Include reachable and unreserved frontier candidates.        
        frontiers = self.assigned_frontiers.values()
        unreserved = [target for target in targets if target not in frontiers]
        valid_motions = []
        for robot_id in self.robot_states:
            for frontier_id in unreserved: 
                if self.is_reachable(robot_id, frontier_id):
                    valid_motions.append((robot_id, frontier_id))
        # Include an abstention action.
        valid_motions.append(-1)
        return valid_motions
    
    def step(self, action: Tuple[int, int] | int) -> Tuple[Dict, float, bool, Dict]:
        """Apply a policy decision and return the next environment state."""
        # TODO: Validate the selected action.
        valid_actions = self.get_valid_actions()
        if action not in valid_actions:
            raise ValueError("Invalid action selected")
        #Apply the selected frontier assignment.
        if action != -1:
            robot_id, frontier_id = action
            self.assigned_frontiers[robot_id] = frontier_id
        #Calculate reward and update episode state.
        reward = self.calculate_reward()
        self.record_episode_data(action, reward)
        termination = self.is_terminated()
        observation = self.get_observation()
        data = {"episode_data": self.data}
        #Return observation, reward, termination, and episode data.
        return  observation, reward, termination, data

    def calculate_reward(self) -> float:
        """Calculate the reward for the latest policy decision."""
        # Reward useful exploration and penalize inefficient decisions.
        reward = 0.0

        # Reward newly explored area.
        if self.explored > self.previous_explored:
            reward += 5.5

        # Penalize inefficiency.
        if self.travel_cost > self.travel_cost_threshold:
            reward -= 5.0
        self.previous_explored = self.explored

        return reward

    def is_terminated(self) -> bool:
        """Check whether the exploration episode has ended."""
        #Check coverage target and maximum episode length.
        if self.explored >= self.coverage_target:
            return True 
        return False 

    def record_episode_data(self, action: Tuple[int, int] | int, reward: float) -> None:
        """Record policy decisions and outcomes for evaluation."""
        # Store selected frontiers, coverage, travel cost,
        # reservations, and reward.
        episode = { 
                   "action": action,
                   "reward": reward,
                   "coverage": self.explored,
                   "travel_cost": self.travel_cost,
                   "assignments": self.assigned_frontiers.copy()
                   }
        self.data.append(episode)