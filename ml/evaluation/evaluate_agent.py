"""Evaluate frozen learned exploration policies outside the ROS 2 packages."""

# TODO: Evaluate only frozen checkpoints on held-out scenarios with the same
# maze, starts, active robots, coverage target, and termination rules used by
# the closest-frontier baseline conditions.
# TODO: Compare single-robot, two-robot, and help-enabled cooperative
# conditions where the learned decision policy is applicable.
# TODO: Measure elapsed time and summed robot distance at the first coverage
# target crossing, coverage over time, status outcomes, and failed runs.
# TODO: Compare fused maps to the reference map, reporting free/occupied label
# accuracy and unknown cells separately, consistent with MetricsCollector.
# TODO: Export per-run metadata, aggregate statistics, and plots in an ML-owned
# results location; keep raw ROS 2 baseline outputs unchanged.
# TODO: Verify an eventual ROS 2 adapter against delayed, stale, blocked, and
# canceled GoalStatus feedback before any on-robot deployment.
