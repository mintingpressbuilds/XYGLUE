"""Healing pipeline models."""

from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4


@dataclass
class ErrorSignature:
    """Structured error signature for matching."""

    error_type: str = ""
    tool: str = ""
    action: str = ""
    message_pattern: str = ""

    def to_string(self) -> str:
        return f"{self.error_type}:{self.tool}:{self.action}:{self.message_pattern}"


@dataclass
class Failure:
    """A detected failure from execution."""

    id: UUID = field(default_factory=uuid4)
    run_id: UUID = field(default_factory=uuid4)
    step_number: int = 0
    error_type: str = ""
    error_message: str = ""
    tool: str = ""
    action: str = ""
    signature: str = ""
    context: dict[str, Any] = field(default_factory=dict)
    recoverable: bool = True

    def get_hierarchical_signatures(self) -> dict[str, str]:
        return {
            "exact": f"{self.error_type}:{self.tool}:{self.action}:{self.error_message[:50]}",
            "domain": f"{self.error_type}:{self.tool}:{self.action}",
            "action": f"{self.error_type}:{self.tool}",
            "generic": self.error_type,
        }


@dataclass
class Fix:
    """A fix to apply for a failure."""

    failure: Failure = field(default_factory=Failure)
    fix_type: str = ""  # retry, modify_params, skip, alternative_tool, escalate
    fix_params: dict[str, Any] = field(default_factory=dict)
    diagnosis: str = ""
    source: str = ""  # pattern, ai, rule
    pattern_id: UUID | None = None
    confidence: float = 0.5


@dataclass
class Diagnosis:
    """Diagnosis of a failure."""

    failure: Failure = field(default_factory=Failure)
    root_cause: str = ""
    fix_type: str = ""
    fix_params: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.5
    reasoning: str = ""


@dataclass
class HealResult:
    """Result of a healing attempt."""

    success: bool = False
    fix_applied: Fix | None = None
    message: str = ""
    duration_ms: int = 0

    @staticmethod
    def failed(message: str) -> "HealResult":
        return HealResult(success=False, message=message)
