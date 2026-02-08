# XYGLUE

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

A thinking-first agent framework that inserts a thinking layer between goal and plan, generating three ranked execution paths before any work begins.

## Installation

```bash
pip install xyglue
```

For AI-powered thinking (optional):

```bash
pip install xyglue[ai]
```

For development:

```bash
pip install -e ".[dev]"
```

## Quick Start

```python
import asyncio
from xyglue import Engine

async def main():
    engine = Engine()
    result = await engine.run("Build a REST API for user management", mode="auto")
    print(result.brief.format())

asyncio.run(main())
```

Output:

```
✅ Complete. Path A succeeded.
🔍 Scout benchmark: web. Standard: code, database.
   2 habits broken. 0 physics respected.
```

No API key needed — rule-based fallbacks work out of the box.

## How It Works

```
USER GOAL
    │
THINKING LAYER ──► Scout ──► Physicist ──► Architect ──► 3 Paths
    │
EXECUTION LAYER ──► Path A → heal/fallthrough → Path B → Path C
    │
CAPTURE LAYER ──► Ground Tracker + Template Library (≥0.95, proven 2-3×)
    │
BRIEF OUTPUT
```

1. **Scout** maps the benchmark — how is this task *typically* done?
2. **Physicist** classifies each element as *physics* (can't change) or *habit* (conventional, breakable)
3. **Architect** generates three paths ranked by divergence:
   - **Path A**: Maximum divergence — break every habit, pull cross-domain
   - **Path B**: Informed hybrid — break habits selectively
   - **Path C**: Optimized benchmark — enhanced conventional approach
4. **Executor** runs paths with self-healing and fallthrough (A → B → C)
5. **Capture** records ground truth and validates templates (0.95 threshold, proven 2-3×)

## Two Modes

| Mode | Behavior |
|------|----------|
| `semi` (default) | Jarvis-style pause. Shows the Brief with three paths, waits for approval |
| `auto` | Full autonomous execution through all three paths with fallthrough |

```python
# Semi mode: review paths before execution
engine = Engine()
result = await engine.run("Build a REST API")
print(result.brief.format())  # Shows paths and options
final = await engine.approve(result, path="A")

# Auto mode: execute immediately
result = await engine.run("Build a REST API", mode="auto")
```

## Three Controls

| Control | Options | Description |
|---------|---------|-------------|
| `mode` | `semi`, `auto` | Pause for approval or run autonomously |
| `divergence` | `low`, `medium`, `high` | How far Path A diverges from the benchmark |
| `learning` | `supervised`, `auto` | Whether templates auto-promote or need approval |

## Full Configuration

```python
engine = Engine(
    api_key="sk-ant-...",       # Optional: enables AI-powered thinking
    mode="semi",                 # semi | auto
    divergence="high",           # low | medium | high
    learning="supervised",       # supervised | auto
    agents={                     # Custom agent names (shown in Brief)
        "scout": "Recon",
        "physicist": "Newton",
        "architect": "Blueprint",
    },
)
```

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

## Project Structure

```
xyglue/
  __init__.py          # Public API: Engine, RunResult, Brief, Tool, etc.
  config.py            # EngineConfig with all settings
  engine.py            # Main orchestrator (thinking → execution → capture)
  sdk.py               # Public Engine wrapper (one import, one class)
  storage.py           # SQLite persistence layer
  thinking/            # Scout, Physicist, Architect agents
  goal/                # Goal processing, normalization, entity extraction
  plan/                # Plan models + checkpoint management
  execute/             # Step executor with timeout, retry, fallback
  heal/                # Failure detection → diagnosis → pattern match → fix
  learn/               # Pattern library + 20 seed patterns
  capture/             # Ground tracker + template library
  brief/               # Brief output formatting
  tools/               # Tool ABC, ToolResult, MockTool, ToolRegistry
```

## Requirements

- Python 3.11+
- `aiosqlite>=0.19.0` (only required dependency)
- `anthropic>=0.25.0` (optional, for AI-powered thinking)

## Contributing

1. Fork the repo and create a feature branch
2. Install dev dependencies: `pip install -e ".[dev]"`
3. Make changes
4. Run checks:
   ```bash
   pytest                    # 263 tests
   ruff check xyglue/       # Lint
   mypy xyglue/             # Type check
   ```
5. Open a pull request

See [CLAUDE.md](CLAUDE.md) for architecture details, code conventions, and how to add features.

## License

MIT
