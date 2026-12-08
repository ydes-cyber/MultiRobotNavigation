# Machine-Learning Exploration Component

This directory is a standalone ML component for investigating learned
exploration policies before they are connected to the ROS 2 cooperative
exploration system. It is intentionally outside the `cooperative_exploration`
and `cooperative_exploration_interfaces` ROS 2 packages: training and offline
evaluation must not alter the current robot bringup or baseline behavior.

## Layout

| Path | Responsibility |
| --- | --- |
| `environment/exploration_environment.py` | Defines the offline training environment and its observation, action, reward, reset, and termination contracts. |
| `training/train_agent.py` | Owns reproducible training configuration, checkpoints, and training summaries. |
| `evaluation/evaluate_agent.py` | Evaluates frozen models using the same scenarios and measurements as the exploration baselines. |

## Eventual ROS 2 integration boundary

The learned policy should propose exploration decisions; the existing
coordinator remains the authority that validates, reserves, transforms, and
publishes goals. This keeps robot-specific navigation and safety behavior in
the existing ROS 2 system.

The eventual adapter must consume the fused `nav_msgs/OccupancyGrid` from
`/shared_map`, shared-frame robot poses, active-goal state, and frontier
candidates. It should return a ranked frontier or an explicit abstention to
the coordinator, not publish `goal_pose`, `waypoints`, or `cmd_vel` directly.
The coordinator can then preserve its reservations, reachability checks,
frame transformation into `/<robot>/map`, and per-goal correlation IDs.

Use the existing interface package rather than creating competing message
types. In particular, integration must account for:

- `cooperative_exploration_interfaces/msg/GoalStatus.msg` for reached,
  blocked, and canceled feedback tied to a robot ID and goal ID. The current
  runtime scaffold still uses JSON on `goal_status`, so the adapter must match
  the finalized coordinator contract rather than assuming the generated
  message is already live.
- `cooperative_exploration_interfaces/srv/EstimateRoute.srv` to request the
  coordinator/navigation route estimate for a local-frame goal, once that
  service is implemented. A learned score must not treat an unreachable
  frontier as actionable.
- Existing `goal_pose` and `goal_status` topics. Only the coordinator should
  issue a selected goal to local navigation and consume the resulting status.

## Evaluation scope

Compare a frozen learned policy with the established closest-frontier
conditions: single robot, two robots without help, and two robots with help.
Use identical maze(s), measured starting poses, active robots, reference map,
coverage target, seeds where applicable, and termination rules. Report the
first-target-crossing elapsed time and total robot distance, coverage over
time, completed/blocked/canceled goals, failed runs, and reference-map free
and occupied label accuracy while tracking unknown cells separately.

## Future work

The TODOs in the Python modules are intentionally unimplemented. They record
the contracts, safety checks, training provenance, and experiments needed
before this component may be integrated. Implementing any item requires a
separate decision about the ML framework, observation/action representation,
and ROS 2 deployment model.
