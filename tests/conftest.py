"""Shared test fixtures for XYGLUE test suite."""

import pytest
from uuid import uuid4

from xyglue.tools.base import MockTool, ToolResult
from xyglue.plan.models import Plan, Step
from xyglue.execute.models import ExecutionContext
from xyglue.learn.patterns import PatternLibrary
from xyglue.learn.seeds import seed_patterns


@pytest.fixture
def mock_tool():
    """A simple mock tool that succeeds."""
    return MockTool(tool_name="test_tool")


@pytest.fixture
def failing_tool():
    """A mock tool that fails."""
    return MockTool(
        tool_name="fail_tool",
        responses=[ToolResult.fail("forced failure")],
    )


@pytest.fixture
def sample_step():
    """A basic step for testing."""
    return Step(
        number=1,
        action="test_action",
        tool="test_tool",
        params={"key": "value"},
        description="Test step",
    )


@pytest.fixture
def sample_plan():
    """A plan with 3 steps for testing."""
    return Plan(
        steps=[
            Step(number=1, action="fetch", tool="http", params={"url": "example.com"}),
            Step(number=2, action="parse", tool="parser", params={"format": "json"}),
            Step(number=3, action="store", tool="database", params={"table": "results"}),
        ],
        tools_required=["http", "parser", "database"],
    )


@pytest.fixture
def execution_context():
    """A basic execution context."""
    return ExecutionContext(
        run_id=uuid4(),
        budget_limit_usd=1.0,
    )


@pytest.fixture
def seeded_library():
    """A pattern library pre-loaded with seed patterns."""
    lib = PatternLibrary()
    seed_patterns(lib)
    return lib
