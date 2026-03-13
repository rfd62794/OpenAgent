from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Abstract base class for all agents in the orchestration system.

    This class defines the core interface that all concrete agent implementations
    must adhere to for proper orchestration.
    """

    @abstractmethod
    def execute(self, *args, **kwargs):
        """Execute the agent's primary task.

        Args:
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.

        Returns:
            The result of the agent's execution.
        """
        pass

    @abstractmethod
    def pause(self):
        """Pause the agent's current execution.

        This method should put the agent in a state where it can be resumed later.
        """
        pass

    @abstractmethod
    def resume(self):
        """Resume the agent's execution from a paused state."""
        pass
