from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseAdapter(ABC):
    """Base class for all integration adapters."""

    @abstractmethod
    def connect(self, config: Dict[str, Any]) -> None:
        """Establish a connection to the integration.

        Args:
            config: Configuration parameters for the connection.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Close the connection to the integration."""
        pass

    @abstractmethod
    def execute(self, operation: str, data: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an operation on the integration.

        Args:
            operation: The operation to perform.
            data: Optional data required for the operation.

        Returns:
            The result of the operation.
        """
        pass


class APIAdapter(BaseAdapter):
    """Adapter for API integrations."""

    def connect(self, config: Dict[str, Any]) -> None:
        """Establish a connection to an API."""
        # Implementation for API connection
        pass

    def disconnect(self) -> None:
        """Close the connection to the API."""
        # Implementation for API disconnection
        pass

    def execute(self, operation: str, data: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an API request."""
        # Implementation for API request execution
        pass


class DatabaseAdapter(BaseAdapter):
    """Adapter for database integrations."""

    def connect(self, config: Dict[str, Any]) -> None:
        """Establish a connection to a database."""
        # Implementation for database connection
        pass

    def disconnect(self) -> None:
        """Close the connection to the database."""
        # Implementation for database disconnection
        pass

    def execute(self, operation: str, data: Optional[Dict[str, Any]] = None) -> Any:
        """Execute a database query or command."""
        # Implementation for database operation execution
        pass


class EventStreamAdapter(BaseAdapter):
    """Adapter for event stream integrations."""

    def connect(self, config: Dict[str, Any]) -> None:
        """Establish a connection to an event stream."""
        # Implementation for event stream connection
        pass

    def disconnect(self) -> None:
        """Close the connection to the event stream."""
        # Implementation for event stream disconnection
        pass

    def execute(self, operation: str, data: Optional[Dict[str, Any]] = None) -> Any:
        """Execute an operation on the event stream."""
        # Implementation for event stream operation execution
        pass
