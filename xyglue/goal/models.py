"""Goal models."""

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4


@dataclass
class GoalContext:
    """Context associated with a goal."""

    domain: str = ""
    entities: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "domain": self.domain,
            "entities": self.entities,
            "keywords": self.keywords,
            "metadata": self.metadata,
        }


@dataclass
class Goal:
    """A processed user goal."""

    id: UUID = field(default_factory=uuid4)
    raw: str = ""
    normalized: str = ""
    context: dict[str, Any] = field(default_factory=dict)
    goal_context: GoalContext = field(default_factory=GoalContext)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": str(self.id),
            "raw": self.raw,
            "normalized": self.normalized,
            "context": self.context,
        }
