"""Tool interface — base classes for all tools."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolResult:
    """Result from a tool execution."""

    success: bool = True
    output: Any = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    duration_ms: int = 0

    @property
    def failed(self) -> bool:
        return not self.success


class ToolError(Exception):
    """Error raised by a tool during execution."""

    def __init__(self, message: str, tool_name: str = "", recoverable: bool = True) -> None:
        super().__init__(message)
        self.tool_name = tool_name
        self.recoverable = recoverable


class Tool(ABC):
    """Abstract base class for all tools."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique name for this tool."""
        ...

    @property
    def description(self) -> str:
        """Human-readable description."""
        return ""

    @abstractmethod
    async def execute(self, params: dict[str, Any]) -> ToolResult:
        """Execute the tool with given parameters."""
        ...

    async def validate(self, params: dict[str, Any]) -> list[str]:
        """Validate parameters before execution. Returns list of issues."""
        return []


class MockTool(Tool):
    """Mock tool for testing."""

    def __init__(
        self, tool_name: str = "mock", responses: list[ToolResult] | None = None
    ) -> None:
        self._name = tool_name
        self._responses = responses or [ToolResult(success=True, output="mock result")]
        self._call_count = 0
        self.calls: list[dict[str, Any]] = []

    @property
    def name(self) -> str:
        return self._name

    async def execute(self, params: dict[str, Any]) -> ToolResult:
        self.calls.append(params)
        result = self._responses[min(self._call_count, len(self._responses) - 1)]
        self._call_count += 1
        return result
