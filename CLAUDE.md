# CLAUDE.md

## Project Overview

XYGLUE is a thinking-first agent framework. It inserts a thinking layer (Scout -> Physicist -> Architect) between goal and plan, generating three ranked execution paths before any work begins.

## Build & Test

```bash
# Install dependencies
pip install -e ".[dev]"

# Verify import
python -c "from xyglue import Engine; print('OK')"

# Full pipeline test (no API key needed)
python -c "
from xyglue import Engine
import asyncio
e = Engine()
r = asyncio.run(e.run('test', mode='auto'))
print(r.brief.format())
"

# Run tests
pytest

# Type checking
mypy xyglue/

# Linting
ruff check xyglue/
```

## Architecture

- **Thinking Layer** (`xyglue/thinking/`): Scout maps benchmarks, Physicist classifies physics vs habit constraints, Architect generates 3 paths (A=max divergence, B=hybrid, C=optimized benchmark)
- **Execution Layer** (`xyglue/execute/`): Runs paths with self-healing fallthrough (A -> B -> C)
- **Healing Pipeline** (`xyglue/heal/`): Detect -> Diagnose -> Pattern match -> Fix. 20 seeded patterns in `xyglue/learn/seeds.py`
- **Capture Layer** (`xyglue/capture/`): Ground tracker records all runs. Template library requires 0.95 quality, proven 2-3x, single failure resets
- **Brief** (`xyglue/brief/`): Output formatting. Semi mode shows thinking + options. Auto mode shows results

## Key Design Decisions

- All imports use `xyglue.` prefix
- Python 3.11+ required (uses `X | Y` union syntax in type annotations)
- Works without API key -- every AI component has rule-based fallbacks
- `aiosqlite` is the only required dependency; `anthropic` is optional
- Template quality threshold is 0.95 with 2-3x validation -- non-negotiable
- Agent names (Scout/Physicist/Architect) are user-customizable at init

## Code Conventions

- Dataclasses for all models with `to_dict()` / `from_dict()` serialization
- Async throughout (`async def` for all pipeline methods)
- Each `__init__.py` exports key classes from its module
- `py.typed` marker present for PEP 561 compliance

## File Layout

```
xyglue/
  __init__.py       -> Engine, RunResult, EngineConfig, Brief, Tool, ToolResult, ToolError, MockTool
  config.py         -> EngineConfig
  engine.py         -> XyglueEngine, RunResult
  sdk.py            -> Engine (public wrapper)
  storage.py        -> Storage (SQLite persistence)
  thinking/         -> Scout, Physicist, Architect, BenchmarkMap, ClassifiedMap, Path, ThinkingResult
  goal/             -> Goal, GoalContext, GoalProcessor
  plan/             -> Plan, Step, Checkpoint, CheckpointManager
  execute/          -> Executor, ExecutionResult, ExecutionContext
  heal/             -> Healer, FailureDetector, Diagnoser, Failure, Fix, HealResult
  learn/            -> Pattern, PatternLibrary, seed_patterns
  capture/          -> GroundTracker, GroundRecord, TemplateLibrary, ProvenTemplate
  brief/            -> Brief, build_brief
  tools/            -> Tool (ABC), ToolResult, ToolError, MockTool
```
