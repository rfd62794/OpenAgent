# OpenAgent v0.1 Architecture Audit

## 1. Current Architecture
OpenAgent v0.1 is structured as a linear pipeline implemented primarily in `openagent/cli.py`. It uses a "Scan-Assess-Write" pattern:
- **`RepoScanner` (`scanner.py`)**: Collects file trees and basic AST information.
- **`DocReader` (`doc_reader.py`)**: Parses the `AGENT_CONTRACT.md` and `CONSTITUTION.md`.
- **`StateAssessor` (`assessor.py`)**: A monolithic class that sends a massive text prompt to an LLM and attempts to parse a strict JSON response.
- **`DirectiveWriter` (`writer.py`)**: Generates target code changes based on the assessment and user intent.
- **`HabitEngine` (`habit_engine.py`)**: Implements a weighted decay model for learning from directive history.

## 2. Component Breakdown
- **`cli.py`**: Acts as the de-facto orchestrator, managing the transition between scanning, assessment, and execution. It also handles the "Git Gate" via `git_gate.py`.
- **`assessor.py`**: Inherently fragile due to reliance on manual prompt engineering and complex regex parsing for JSON extraction.
- **`memory.py`**: Manages local state persistence in `/memory`.
- **`state_writer.py`**: Handles updates to `docs/state/current.md`.

## 3. Agent Management
In v0.1, the "Agent" is implicit. The logic for how an agent behaves is hardcoded into the pipeline steps rather than being a modular entity. There is no concept of switching agents or collaborative auditing; the system behaves as a single-pass executor.

## 4. Limitations & Pain Points
- **Monolithic CLI**: `run_flow()` in `cli.py` is over-burdened with logic, making it difficult to test in isolation.
- **Fragile Parsing**: `assessor.py` frequently requires manual intervention if the LLM output deviates slightly from the JSON schema.
- **Lack of Collaboration**: No native way for multiple agents (e.g., a "Security Agent" and a "Code Agent") to peer-review assessments.
- **Standardization Gap**: Re-invents tool calling and session management instead of using a standard SDK.
