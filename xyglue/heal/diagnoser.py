"""Diagnoser — rule-based diagnosis with AI fallback."""

import json
from typing import Any

from xyglue.heal.models import Failure


class Diagnoser:
    """Diagnoses failures and suggests fixes."""

    RULE_FIXES: dict[str, dict[str, Any]] = {
        "timeout": {
            "fix_type": "retry",
            "fix_params": {"multiply_timeout": 2},
            "confidence": 0.7,
        },
        "rate_limit": {
            "fix_type": "retry",
            "fix_params": {"delay_ms": 5000},
            "confidence": 0.8,
        },
        "network": {
            "fix_type": "retry",
            "fix_params": {"delay_ms": 2000},
            "confidence": 0.6,
        },
        "not_found": {
            "fix_type": "modify_params",
            "fix_params": {"check_url": True},
            "confidence": 0.5,
        },
        "validation": {
            "fix_type": "modify_params",
            "fix_params": {"revalidate": True},
            "confidence": 0.6,
        },
        "auth": {
            "fix_type": "escalate",
            "fix_params": {},
            "confidence": 0.3,
        },
        "permission": {
            "fix_type": "escalate",
            "fix_params": {},
            "confidence": 0.3,
        },
        "resource": {
            "fix_type": "retry",
            "fix_params": {"reduce_batch": True},
            "confidence": 0.5,
        },
    }

    def __init__(
        self,
        ai_client: Any = None,
        model: str = "claude-sonnet-4-20250514",
    ) -> None:
        self.ai_client = ai_client
        self.model = model

    async def diagnose(self, failure: Failure) -> dict[str, Any]:
        # Try rule-based first
        rule_fix = self.RULE_FIXES.get(failure.error_type)
        if rule_fix:
            return {
                "diagnosis": f"Rule-based: {failure.error_type} detected",
                "fix_type": rule_fix["fix_type"],
                "fix_params": rule_fix["fix_params"],
                "confidence": rule_fix["confidence"],
            }

        # AI fallback
        if self.ai_client:
            return await self._ai_diagnose(failure)

        # Default
        return {
            "diagnosis": f"Unknown error: {failure.error_message[:100]}",
            "fix_type": "retry",
            "fix_params": {},
            "confidence": 0.3,
        }

    async def _ai_diagnose(self, failure: Failure) -> dict[str, Any]:
        prompt = f"""Diagnose this execution failure and suggest a fix.

Error type: {failure.error_type}
Error message: {failure.error_message}
Tool: {failure.tool}
Action: {failure.action}

Respond with JSON:
{{"diagnosis": "root cause", "fix_type": "retry|modify_params|skip|alternative_tool|escalate",
  "fix_params": {{}}, "confidence": 0.0-1.0}}

Respond ONLY with JSON."""

        try:
            response = await self.ai_client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            text = response.content[0].text.strip()
            for prefix in ["```json", "```"]:
                if text.startswith(prefix):
                    text = text[len(prefix) :]
            if text.endswith("```"):
                text = text[:-3]
            return json.loads(text.strip())
        except Exception:
            return {
                "diagnosis": "AI diagnosis failed",
                "fix_type": "retry",
                "fix_params": {},
                "confidence": 0.3,
            }
