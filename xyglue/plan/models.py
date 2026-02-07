"""Plan models — Plan, Step, Checkpoint."""

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4


@dataclass
class Checkpoint:
    """A checkpoint saved during execution."""

    id: UUID = field(default_factory=uuid4)
    step_number: int = 0
    state: dict[str, Any] = field(default_factory=dict)
    outputs: list[Any] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": str(self.id),
            "step_number": self.step_number,
            "state": self.state,
        }


@dataclass
class Step:
    """A single step in an execution plan."""

    number: int = 0
    action: str = ""
    tool: str = ""
    params: dict[str, Any] = field(default_factory=dict)
    description: str = ""
    checkpoint: bool = False
    idempotent: bool = True
    timeout_ms: int = 30000
    fallback_tool: str | None = None
    fallback_params: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "action": self.action,
            "tool": self.tool,
            "params": self.params,
            "description": self.description,
            "checkpoint": self.checkpoint,
            "idempotent": self.idempotent,
            "timeout_ms": self.timeout_ms,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Step":
        return cls(
            number=data.get("number", 0),
            action=data.get("action", ""),
            tool=data.get("tool", ""),
            params=data.get("params", {}),
            description=data.get("description", ""),
            checkpoint=data.get("checkpoint", False),
            idempotent=data.get("idempotent", True),
            timeout_ms=data.get("timeout_ms", 30000),
        )


@dataclass
class Plan:
    """An execution plan composed of steps."""

    id: UUID = field(default_factory=uuid4)
    goal_id: UUID | None = None
    path_id: str = ""
    steps: list[Step] = field(default_factory=list)
    tools_required: list[str] = field(default_factory=list)
    estimated_duration_ms: int = 0
    checkpoints: list[Checkpoint] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": str(self.id),
            "path_id": self.path_id,
            "steps": [s.to_dict() for s in self.steps],
            "tools_required": self.tools_required,
            "estimated_duration_ms": self.estimated_duration_ms,
        }
