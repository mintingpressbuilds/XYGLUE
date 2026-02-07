# XYGLUE

A thinking-first agent framework. Every other framework starts at: receive goal, plan, execute, output. XYGLUE inserts a thinking layer between goal and plan that fundamentally changes what gets planned.

## Architecture

```
USER GOAL
    |
THINKING LAYER --> Scout --> Physicist --> Architect --> 3 Paths
    |
EXECUTION LAYER --> Path A -> heal/fallthrough -> Path B -> heal/fallthrough -> Path C
    |
CAPTURE LAYER --> Ground Tracker + Template Library (>=0.95, proven 2-3x)
    |
BRIEF OUTPUT
```

### Three Layers

- **Thinking Layer** -- Scout, Physicist, Architect agents analyze benchmarks, classify constraints, and generate three ranked paths
- **Execution Layer** -- Self-healing engine with checkpointing, healing, and fallthrough
- **Capture Layer** -- Template library with 0.95/1.0 quality threshold, proven 2-3x before entry

### Two Modes

- `semi` (default) -- Jarvis-style pause. Shows the Brief, waits for approval
- `auto` -- Full autonomous execution through all three paths

### Three Controls

- `mode` -- `semi` or `auto`
- `divergence` -- `low`, `medium`, or `high`
- `learning` -- `supervised` or `auto`

## Installation

```bash
pip install xyglue
```

For AI-powered thinking (optional):

```bash
pip install xyglue[ai]
```

## Quick Start

```python
import asyncio
from xyglue import Engine

async def main():
    # Without API key: rule-based fallbacks (works out of the box)
    engine = Engine()
    result = await engine.run("Build a REST API for user management", mode="auto")
    print(result.brief.format())

    # With API key: AI-powered thinking layer
    engine = Engine(api_key="sk-ant-...")
    result = await engine.run("Build a REST API for user management")
    # Semi mode returns a pending result with a Brief
    print(result.brief.format())
    # Approve and execute
    final = await engine.approve(result, path="A")

asyncio.run(main())
```

## Full Configuration

```python
engine = Engine(
    api_key="sk-ant-...",
    mode="semi",
    divergence="high",
    learning="supervised",
    agents={
        "scout": "Recon",
        "physicist": "Newton",
        "architect": "Blueprint",
    },
)
```

Agent names are user-customizable and appear in Brief output.

## Custom Tools

```python
from xyglue import Tool, ToolResult

class MyTool(Tool):
    @property
    def name(self) -> str:
        return "my_tool"

    async def execute(self, params: dict) -> ToolResult:
        return ToolResult(success=True, output="done")

engine = Engine()
engine.register_tool(MyTool())
```

## How It Works

1. **Scout** maps the benchmark -- how is this task *typically* done?
2. **Physicist** classifies each element as *physics* (can't change) or *habit* (conventional, breakable)
3. **Architect** generates three paths ranked by divergence:
   - **Path A**: Maximum divergence -- break every habit, pull cross-domain
   - **Path B**: Informed hybrid -- break habits selectively
   - **Path C**: Optimized benchmark -- enhanced conventional approach
4. **Executor** runs paths with self-healing and fallthrough (A -> B -> C)
5. **Capture** records ground truth and validates templates (0.95 threshold, proven 2-3x)

## Project Structure

```
xyglue/
  __init__.py          # Public API
  config.py            # Engine configuration
  engine.py            # Main orchestrator
  sdk.py               # Public Engine wrapper
  storage.py           # SQLite persistence
  thinking/            # Scout, Physicist, Architect
  goal/                # Goal processing
  plan/                # Plan models + checkpointing
  execute/             # Step executor
  heal/                # Failure detection, diagnosis, healing
  learn/               # Pattern library + 20 seed patterns
  capture/             # Ground tracker + template library
  brief/               # Brief output formatting
  tools/               # Tool interface
```

## Requirements

- Python 3.12+
- `aiosqlite>=0.19.0`
- `anthropic>=0.25.0` (optional, for AI-powered thinking)

## License

MIT
