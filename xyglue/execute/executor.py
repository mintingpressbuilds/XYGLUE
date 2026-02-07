"""Executor — executes plans and steps using registered tools."""

import time
from typing import Any

from xyglue.plan.models import Plan, Step
from xyglue.execute.models import ExecutionResult, ExecutionContext
from xyglue.tools.base import Tool, ToolResult


class Executor:
    """Executes plans step by step with tool dispatch."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register_tool(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    async def execute_plan(
        self, plan: Plan, ctx: ExecutionContext
    ) -> list[ExecutionResult]:
        results: list[ExecutionResult] = []
        for step in plan.steps:
            step_ctx = ExecutionContext(
                run_id=ctx.run_id,
                step_number=step.number,
                previous_results=results,
            )
            result = await self.execute_step(step, step_ctx)
            results.append(result)
            if result.failed:
                break
        return results

    async def execute_step(
        self, step: Step, ctx: ExecutionContext
    ) -> ExecutionResult:
        start = time.time()
        tool = self._tools.get(step.tool)

        if tool is None:
            # No tool registered — simulate success for rule-based mode
            return ExecutionResult(
                step_number=step.number,
                success=True,
                output=f"Simulated: {step.description}",
                tool_used=step.tool,
                duration_ms=int((time.time() - start) * 1000),
            )

        try:
            issues = await tool.validate(step.params)
            if issues:
                return ExecutionResult(
                    step_number=step.number,
                    success=False,
                    error=f"Validation failed: {'; '.join(issues)}",
                    tool_used=step.tool,
                    duration_ms=int((time.time() - start) * 1000),
                )
            result = await tool.execute(step.params)
            return ExecutionResult(
                step_number=step.number,
                success=result.success,
                output=result.output,
                error=result.error,
                tool_used=step.tool,
                duration_ms=int((time.time() - start) * 1000),
                metadata=result.metadata,
            )
        except Exception as e:
            return ExecutionResult(
                step_number=step.number,
                success=False,
                error=str(e),
                tool_used=step.tool,
                duration_ms=int((time.time() - start) * 1000),
            )

    async def try_fallbacks(
        self, step: Step, ctx: ExecutionContext
    ) -> ExecutionResult | None:
        if step.fallback_tool:
            fallback_step = Step(
                number=step.number,
                action=step.action,
                tool=step.fallback_tool,
                params=step.fallback_params or step.params,
                description=f"Fallback: {step.description}",
                timeout_ms=step.timeout_ms,
            )
            return await self.execute_step(fallback_step, ctx)
        return None
