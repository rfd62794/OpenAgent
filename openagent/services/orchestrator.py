from typing import Dict, List, Optional
from uuid import UUID

from models.agent import Agent
from models.task import Task


class Orchestrator:
    """
    The Orchestrator service manages the lifecycle of agents and delegates tasks between them.
    """

    def __init__(self):
        self.agents: Dict[UUID, Agent] = {}
        self.tasks: Dict[UUID, Task] = {}

    def register_agent(self, agent: Agent) -> UUID:
        """
        Register a new agent with the orchestrator.

        Args:
            agent: The agent to register.

        Returns:
            The UUID of the registered agent.
        """
        agent_id = agent.id
        self.agents[agent_id] = agent
        return agent_id

    def unregister_agent(self, agent_id: UUID) -> bool:
        """
        Unregister an agent from the orchestrator.

        Args:
            agent_id: The UUID of the agent to unregister.

        Returns:
            True if the agent was successfully unregistered, False otherwise.
        """
        if agent_id in self.agents:
            del self.agents[agent_id]
            return True
        return False

    def create_task(self, task: Task) -> UUID:
        """
        Create a new task to be delegated to an agent.

class AgentRegistry:
    """
    A registry to track available agents and their capabilities.
    """

    def __init__(self):
        self._agents = {}

    def register_agent(self, agent_id, capabilities):
        """
        Register an agent with its capabilities.

        Args:
            agent_id (str): Unique identifier for the agent.
            capabilities (dict): Dictionary describing the agent's capabilities.
        """
        if agent_id in self._agents:
            raise ValueError(f"Agent {agent_id} is already registered.")
        self._agents[agent_id] = capabilities

    def unregister_agent(self, agent_id):
        """
        Unregister an agent.

        Args:
            agent_id (str): Unique identifier for the agent.
        """
        if agent_id not in self._agents:
            raise ValueError(f"Agent {agent_id} is not registered.")
        del self._agents[agent_id]

    def get_agent_capabilities(self, agent_id):
        """
        Get the capabilities of a registered agent.

        Args:
            agent_id (str): Unique identifier for the agent.

        Returns:
            dict: The capabilities of the agent.
        """
        if agent_id not in self._agents:
            raise ValueError(f"Agent {agent_id} is not registered.")
        return self._agents[agent_id]

    def list_agents(self):
        """
        List all registered agents.

        Returns:
            list: A list of registered agent IDs.
        """
        return list(self._agents.keys())

    def find_agents_by_capability(self, capability):
        """
        Find all agents that have a specific capability.

        Args:
            capability (str): The capability to search for.

        Returns:
            list: A list of agent IDs that have the specified capability.
        """
        return [agent_id for agent_id, caps in self._agents.items() if capability in caps]
        Args:
            task: The task to create.

        Returns:
            The UUID of the created task.
        """
        task_id = task.id
        self.tasks[task_id] = task
        return task_id

    def delegate_task(self, task_id: UUID, agent_id: UUID) -> bool:
        """
        Delegate a task to a specific agent.

        Args:
            task_id: The UUID of the task to delegate.
            agent_id: The UUID of the agent to delegate the task to.

        Returns:
            True if the task was successfully delegated, False otherwise.
        """
        if task_id in self.tasks and agent_id in self.agents:
            self.agents[agent_id].assign_task(self.tasks[task_id])
            return True
        return False

    def get_available_agents(self) -> List[Agent]:
        """
        Get a list of all available agents.

        Returns:
            A list of available agents.
        """
        return [agent for agent in self.agents.values() if agent.is_available()]

    def get_task_status(self, task_id: UUID) -> Optional[str]:
        """
        Get the status of a task.

        Args:
            task_id: The UUID of the task.

        Returns:
            The status of the task if it exists, None otherwise.
        """
        if task_id in self.tasks:
            return self.tasks[task_id].status
        return None
