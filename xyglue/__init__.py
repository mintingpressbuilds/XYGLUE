"""XYGLUE — A thinking-first agent framework."""

from xyglue.sdk import Engine
from xyglue.engine import RunResult
from xyglue.config import EngineConfig
from xyglue.brief.brief import Brief
from xyglue.tools.base import Tool, ToolResult, ToolError, MockTool

__all__ = [
    "Engine",
    "RunResult",
    "EngineConfig",
    "Brief",
    "Tool",
    "ToolResult",
    "ToolError",
    "MockTool",
]

__version__ = "0.1.0"
