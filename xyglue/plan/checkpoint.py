"""Checkpoint management — save and restore execution state."""

from dataclasses import dataclass, field
from typing import Any

from xyglue.plan.models import Step, Checkpoint


@dataclass
class CheckpointRules:
    """Rules for when to create checkpoints."""

    checkpoint_every_n_steps: int = 3
    checkpoint_on_tool_change: bool = True
    checkpoint_before_risky: bool = True
    risky_tools: list[str] = field(
        default_factory=lambda: ["database", "email", "files"]
    )


class CheckpointManager:
    """Manages checkpoints during plan execution."""

    def __init__(self, rules: CheckpointRules | None = None) -> None:
        self.rules = rules or CheckpointRules()
        self._checkpoints: list[Checkpoint] = []

    def enrich_plan_checkpoints(self, steps: list[Step]) -> list[Step]:
        """Add checkpoint flags to steps based on rules."""
        prev_tool = None
        for i, step in enumerate(steps):
            if step.checkpoint:
                pass  # Already marked
            elif (i + 1) % self.rules.checkpoint_every_n_steps == 0:
                step.checkpoint = True
            elif (
                self.rules.checkpoint_on_tool_change
                and prev_tool
                and step.tool != prev_tool
            ):
                step.checkpoint = True
            elif (
                self.rules.checkpoint_before_risky
                and step.tool in self.rules.risky_tools
            ):
                step.checkpoint = True
            prev_tool = step.tool
        return steps

    def save(
        self,
        step_number: int,
        state: dict[str, Any],
        outputs: list[Any] | None = None,
    ) -> Checkpoint:
        cp = Checkpoint(step_number=step_number, state=state, outputs=outputs or [])
        self._checkpoints.append(cp)
        return cp

    def get_latest(self) -> Checkpoint | None:
        return self._checkpoints[-1] if self._checkpoints else None

    def get_all(self) -> list[Checkpoint]:
        return list(self._checkpoints)

    def clear(self) -> None:
        self._checkpoints.clear()
