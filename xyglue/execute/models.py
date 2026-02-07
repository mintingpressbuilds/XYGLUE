"""Execution models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4


@dataclass
class ExecutionContext:
    """Context for step execution."""

    run_id: UUID = field(default_factory=uuid4)
    step_number: int = 0
    previous_results: list[ExecutionResult] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class ExecutionError(Exception):
    """Error during execution."""

    def __init__(
        self, message: str, step_number: int = 0, recoverable: bool = True
    ) -> None:
        super().__init__(message)
        self.step_number = step_number
        self.recoverable = recoverable


@dataclass
class ExecutionResult:
    """Result from executing a step."""

    id: UUID = field(default_factory=uuid4)
    step_number: int = 0
    success: bool = True
    output: Any = None
    error: str | None = None
    tool_used: str = ""
    duration_ms: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def failed(self) -> bool:
        return not self.success

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": str(self.id),
            "step_number": self.step_number,
            "success": self.success,
            "error": self.error,
            "tool_used": self.tool_used,
            "duration_ms": self.duration_ms,
        }
