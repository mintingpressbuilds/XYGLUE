"""Failure detector — classifies execution failures."""

import re
from uuid import UUID

from xyglue.plan.models import Step
from xyglue.execute.models import ExecutionResult
from xyglue.heal.models import Failure


class FailureDetector:
    """Detects and classifies failures from execution results."""

    ERROR_PATTERNS: dict[str, list[str]] = {
        "timeout": [r"timeout", r"timed?\s*out", r"deadline exceeded"],
        "auth": [r"auth", r"unauthorized", r"forbidden", r"401", r"403"],
        "not_found": [r"not found", r"404", r"no such", r"missing"],
        "rate_limit": [
            r"rate limit", r"too many requests", r"429", r"throttl",
        ],
        "network": [
            r"connection", r"network", r"dns", r"unreachable", r"ECONNREFUSED",
        ],
        "validation": [
            r"invalid", r"validation", r"malformed", r"bad request", r"400",
        ],
        "permission": [r"permission", r"denied", r"access"],
        "resource": [r"out of memory", r"disk full", r"quota", r"resource"],
    }

    def detect(
        self, run_id: UUID, step: Step, result: ExecutionResult
    ) -> Failure | None:
        if result.success:
            return None

        error_msg = result.error or ""
        error_type = self._classify_error(error_msg)
        signature = f"{error_type}:{step.tool}:{step.action}:{error_msg[:50]}"

        return Failure(
            run_id=run_id,
            step_number=step.number,
            error_type=error_type,
            error_message=error_msg,
            tool=step.tool,
            action=step.action,
            signature=signature,
            recoverable=self._is_recoverable(error_type),
        )

    def _classify_error(self, error_msg: str) -> str:
        error_lower = error_msg.lower()
        for error_type, patterns in self.ERROR_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, error_lower):
                    return error_type
        return "unknown"

    def _is_recoverable(self, error_type: str) -> bool:
        non_recoverable = {"auth", "permission"}
        return error_type not in non_recoverable
