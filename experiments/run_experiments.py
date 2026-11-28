"""Run repeatable cooperative exploration experiments."""

class ExperimentRunner:
    def __init__(self, repetitions: int = 5):
        # TODO: Store repetition count.
        # TODO: Define experiment output directory.
        # TODO: Define experiment conditions.
        pass

    def run_single_robot_baseline(self) -> None:
        """Run one MBot with closest-frontier assignment."""
        # TODO: Select robot1 and disable help.
        pass

    def run_two_robot_baseline(self) -> None:
        """Run two MBots with closest-frontier assignment."""
        # TODO: Select both robots and disable help.
        pass

    def run_two_robot_help(self) -> None:
        """Run two MBots with closest-frontier assignment and help enabled."""
        # TODO: Use the same starting poses, maze and target coverage as the baselines.
        pass

    def repeat_experiment(self, experiment_function) -> None:
        """Repeat an experiment multiple times."""
        # TODO: Execute function for each repetition.
        pass

    def save_experiment_metadata(self, condition: str) -> None:
        """Save experiment configuration and metadata."""
        # TODO: Record condition and repetition.
        pass


def main():
    runner = ExperimentRunner(repetitions=5)

    # TODO: Execute single-robot closest-frontier condition.
    # TODO: Execute two-robot closest-frontier condition.
    # TODO: Execute two-robot help condition.
    # TODO: Save experiment data.


if __name__ == '__main__':
    main()
