"""Define the offline environment contract for learned exploration."""

from typing import Dict, List, Optional, Tuple

from copy import deepcopy # codesn't modify make copy for learning 

class CooperativeExplorationEnv:
    def __init__(self, config: Dict):
        """Initialize the exploration environment."""
        # TODO: Store environment configuration.
        self.environment = config
        
        # TODO: Initialize robot states, map, and round data.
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
        self.max_steps = config.get("max_steps", 100) # max number of decisions
        self.step_count = 0

    def reset(self, scenario: Optional[Dict] = None, seed: Optional[int] = None) -> Dict:
        """Reset the environment and return the initial observation."""
        # Reset the map and robot positions.
        scenario = scenario if scenario is not None else self.environment # environ now gets to reset form the config 
        self.map = deepcopy(scenario["map"])
        self.robot_states = deepcopy(scenario["robot_poses"])
        #Initialize assigned areas and targets.
        self.exploration_targets = deepcopy(scenario["exploration_targets"])
        self.total_targets = len(self.exploration_targets)
        self.assigned_frontiers = {}
        self.data = []
        #reset exploration 
        self.explored = 0.0
        self.travel_cost = 0.0
        self.previous_explored = 0.0
        self.help_request = {}
        self.step_count = 0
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
        #Validate the selected action.
        distance = 0.0
        valid_actions = self.get_valid_actions()
        if action not in valid_actions:
            raise ValueError("Invalid action selected")
        
        #Apply the selected frontier assignment.
        if action != -1:
            robot_id, frontier_id = action
            
            # robot current position 
            current_poses = self.robot_states[robot_id]
            
            #Calc Euclidean distance 
            distance = ((frontier_id[0]- current_poses[0]) **2 + (frontier_id[1] - current_poses[1]) **2 ) ** 0.5
            self.robot_states[robot_id] = frontier_id # update the robot position
            self.travel_cost += distance
            
            #Marked as explored 
            self.exploration_targets.remove(frontier_id)
            
            # Update coverage.
            self.explored = (self.total_targets - len(self.exploration_targets)) / self.total_targets if self.total_targets else 1.0# % valulate 
            
            #Get rid of the last assigned exploration area
            self.assigned_frontiers.pop(robot_id, None)
            
        #Calculate reward and update round state.
        reward = self.calculate_reward(distance)
        self.record_round_data(action, reward)
        self.step_count += 1 
        termination = self.is_terminated()
        observation = self.get_observation()
        data = {"coverage": self.explored, 
                "travel_cost": self.travel_cost,
                "completion_time" : len(self.data),
                "round_data": self.data
                }
        #Return observation, reward, termination, and round data.
        return  observation, reward, termination, data

    def calculate_reward(self, distance: float = 0.0) -> float:
        """Calculate the reward for the latest policy decision."""
        # Reward useful exploration and penalize inefficient decisions.
        reward = 0.0

        # Reward newly explored area.
        if self.explored > self.previous_explored:
            reward += 5.5

        # Penalize inefficiency.
        reward -= distance * 0.1
        
        self.previous_explored = self.explored

        return reward

    def is_terminated(self) -> bool:
        """Check whether the exploration round has ended."""
        #Check coverage target and maximum round length.
        if self.explored >= self.coverage_target:
            return True
        # check if max number of deciisions
        if self.step_count >= self.max_steps:
            return True  
        
        if not self.exploration_targets:
            return True
        return False 


    def record_round_data(self, action: Tuple[int, int] | int, reward: float) -> None:
        """Record policy decisions and outcomes for evaluation."""
        # Store selected frontiers, coverage, travel cost,
        # reservations, and reward.
        round = { 
                   "action": action,
                   "reward": reward,
                   "coverage": self.explored,
                   "travel_cost": self.travel_cost,
                   "assignments": self.assigned_frontiers.copy()
                   }
        self.data.append(round)