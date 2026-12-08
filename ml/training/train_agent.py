
"""Train exploration policies against the standalone offline environment."""

from typing import Dict, List, Tuple 
import yaml 
import random 
import pickle  # this is for putting it in directory 
import json 
import os 
from copy import deepcopy 

def load_config(config_path: str) -> Dict: # config setting used to generate scenarios
    """Load a versioned environment configuration."""

    #Load the environment configuration.
    with open(config_path, "r") as config_file:
        environment_config = yaml.safe_load(config_file)

    #Validate the configuration version.
    if "version" not in environment_config:
        raise ValueError("Configuration version is missing")
    return environment_config 

def create_possibilities(config: Dict, seed: int) -> Tuple:
    """Create reproducible training and validation possibilities."""

    # TODO: Generate possibilities using the supplied configuration and seed.
    random_outcomes = random.Random(seed)

    # TODO: Separate training, validation, and held-out evaluation possibilities.
    training = [] # what agents learn from
    validation = [] # what is used to tune the learning 
    evaluation =[] # unforeseen possibilities to measure the final performance 
    
    # Get position targets and round number 
    robot_poses = config["robot_poses"]
    exploration_targets = config["exploration_targets"]
    grid = config["map"]
    outcomes = config.get("num_possibilities", 100)
    
    # make the cut offs for 70/15/15
    train_cutoff = int(0.70 * outcomes)
    valid_cutoff = int(0.85 * outcomes)
    
    # Create a copy of the initial environment configuration.
    for outcome in range(outcomes):
        copy = {
            "map": deepcopy(grid),
            "robot_poses": deepcopy(robot_poses),
            "exploration_targets": deepcopy(exploration_targets)
        }
        # Randomize the exploration targets Shuffle impor
        random_outcomes.shuffle(copy["exploration_targets"])
        
        # Assign the possibility to the training, validation, or evaluation group 70/15/15 balanced
        if outcome < train_cutoff: 
            training.append(copy)
        elif outcome >= train_cutoff and outcome < valid_cutoff: 
            validation.append(copy)
        else:
            evaluation.append(copy)
        
    # Return the three groups of possibilities.

    return training, validation, evaluation

def initialize_policy(config: Dict):
    """Initialize the learned exploration policy."""
    # TODO: Select and document the ML framework and policy class. ( Tabular Q- learning policy )
    alpha = config.get("alpha", 0.1)  # controls how much the new info changes the existing q-vale (learning_rate)
    gamma = config.get("gamma", 0.95) # gamma determines how much q-learning agenct values the future rewards in comparison to the immediate 
    exploration_rate = config .get("exploration_rate", 1.0)
    # Initialize the policy and its parameters.
    q_table = {}
    policy = {
        "alpha" : alpha,
        "gamma" : gamma,
        "exploration_rate" : exploration_rate,
        "q_table" : q_table 
    }
    return policy 

def select_action(policy: Dict, valid_actions: List, state):
    """Select an action using an epsilon-greedy policy."""
    # TODO: Choose between exploration and exploitation.
    # get exploration rate
    exploration_rate = policy["exploration_rate"]
    # mock exploration random_varibale action random.random = 0-1 when exploration is 0 condition is always false 
    if random.random() < exploration_rate: 
        return random.choice(valid_actions)
    
    # Choose table with the highest q value 
    q_table = policy["q_table"]
    state_values = q_table.get(state, {})
    action = max(valid_actions, key=lambda action:state_values.get(action, 0.0))
    return action

def get_state(observation: Dict) -> tuple:
    """Convert an environment observation into a hashable state."""
    # TODO: Extract robot positions and frontier information.
    robot_poses = observation["robot_poses"]
    exploration_targets = observation["exploration_targets"]
    # TODO: Convert the extracted information into a tuple.
    state = (tuple(sorted(robot_poses.items())), # This sorts the robot positions and the targets ascending order  x and y coord 
          tuple(sorted(exploration_targets))
    ) 
    return state 
    
def train_policy(environment, policy, config: Dict) -> Dict:
    """Train the exploration policy using the offline environment."""

    # TODO: Run training episodes.
    rounds = config.get("rounds", 1000)
    # TODO: Collect episode outcomes.
    round_results = []
    # TODO: Update policy parameters using collected experience.
    for r in range(rounds):
        observation = environment.reset() # reset envir
        round_rewards = 0.0  # round tracking 
        terminated = False 
        while not terminated: # repeat till round terminates
            valid_actions = environment.get_valid_actions()
            
             # TODO: Convert the observation into a state representation.
            state = get_state(observation)
            
            # TODO: Select an action using the current policy.
            action = select_action(policy, valid_actions, state)
            
            # TODO: Apply the action and receive the next observation,
            # reward, termination status, and additional information.
            next_obs, reward, terminated, data = environment.step(action)
           
            # TODO: Accumulate the episode reward.
            round_rewards += reward 
            observation = next_obs  # update obs
            
            # TODO: Update the Q-table using the Q-learning equation.
            q_table = policy["q_table"]
            alpha = policy["alpha"]
            gamma = policy["gamma"]
            next_state = get_state(next_obs)# environment after the selected action was executed 
           
            # Check if current sate exist 
            if state not in q_table:
                q_table[state] = {}
            current_q = q_table[state].get(action, 0.0)
           
            # Determine the max expected future rewards if terninated none given 
            if terminated:
                future_q = 0.0
            else:
                # Get actions of next sate 
                next_actions = environment.get_valid_actions()
                #find max q-value in actions  if none = 0.0
                future_q = max(q_table.get(next_state, {}).get(next_action, 0.0) for next_action in next_actions) if next_actions else 0.0
            #[Q(s,a) -> Q(s,a)+ alpha[r+ gamma*max Q(s',a')-Q(s,a)]
            q_table[state][action] = current_q + alpha * (reward + gamma * future_q - current_q)
       
        round_results.append(round_rewards)
            
    # return training stat 
    training_stats ={
        "rounds" : rounds,
        "rounds_rewards": round_results, 
        "average_reward" : sum(round_results)/ len(round_results) if round_results else 0.0 # this gives average 
        }
    return training_stats 
        
def validate_policy(environment, policy, scenarios: List) -> Dict:
    """Evaluate policy performance on validation possibilities."""
   
    #intialize coverage travel
    coverage =  []
    travel_cost = []
    completion_time = []
    
    # Run the policy on validation possibilities.
    for scenario in scenarios:
        observation = environment.reset(scenario)#Reset the envir
        terminated = False
        data ={}
        
        # get  highest q for every round while  round is still running 
        while not terminated: 
            state = get_state(observation) # obs-> state conversion 
            valid_actions = environment.get_valid_actions() # valid actions
            
            # Choose action with the highet q -value 
            q_table = policy["q_table"]
            state_values = q_table.get(state, {})
            action = max(valid_actions, key=lambda action: state_values.get(action, 0.0))

            # execture selected action
            next_obs, reward, terminated, data = environment.step(action)
            observation = next_obs 
            
        # Measure coverage, travel cost, and completion time.
        coverage.append(data["coverage"])  # total area of map explored 
        travel_cost.append(data["travel_cost"]) # how far 
        completion_time.append(data["completion_time"])
            
    # average performance 
    performance = {
        "average_travel_cost": sum(travel_cost) / len(travel_cost) if travel_cost else 0.0,
        "average_completion_time": sum(completion_time)/ len(completion_time) if completion_time else 0.0,
        "average_coverage" : sum(coverage)/ len(coverage) if coverage else 0.0
        }



        
    # TODO: Return results.
    return performance


def save_checkpoint(policy, config: Dict, training_stats: Dict) -> None:
    """Save the trained policy and its experiment metadata."""

    # Make the dierection where the checkpoints/results will be stored
    os.makedirs("ml/models/checkpoints", exist_ok=True)
    
    # Make checkpoint saving the policies configuration and the training statisticis of the robot 
    checkpoint_data ={
        "policy": policy,
        "config" : config,
        "training_stats": training_stats 
    }
    file_path = "ml/models/checkpoints/q_learning_policy.pkl"  # location
    with open(file_path, "wb") as file:
        pickle.dump(checkpoint_data, file) 
        
    # Can i load this back 
    with open(file_path, "rb") as file: 
        loaded_checkpt = pickle.load(file)
        load_policy  = loaded_checkpt["policy"]
        load_qtable  = loaded_checkpt["policy"]["q_table"]


def freeze_policy(policy):
    """Freeze the selected policy for later evaluation."""
    # TODO: Disable further policy updates.
    policy["exploration_rate"] = 0.0 # stops rand exploration
    policy["alpha"] = 0.0 # prevent q_table updating due to the equation
    
    
    # deterministic evaluation behavior done through selection action
