# OpenAgent v0.2 Upgrade Specification

## 1. Vision (Summary)
Upgrade OpenAgent from a monolithic CLI to a modular, ADK-powered framework that enhances orchestration, tool management, and multi-agent synergy while maintaining strict constitutional governance.

## 2. Upgrade Scope

### Phase 1: Foundation (The ADK Core)
- **ADK Integration**: Replace custom orchestration in `cli.py` with the ADK `Orchestrator`.
- **Component Refactoring**: Move `StateAssessor` and `DirectiveWriter` into specialized ADK `Agent` classes.
- **Skill Export**: Register `RepoScanner`, `DocReader`, and `StateWriter` as ADK `@tool` decorated functions.
- **Backward Compatibility**: Ensure existing `AGENT_CONTRACT.md` and `current.md` schemas remain supported.

### Phase 2: Enhanced Capabilities
- **Multi-Agent Flow**: Implement a collaborative session where an "Auditor" agent explicitly approves the "Developer" agent's directive before it is presented to the user.
- **Habit Integration**: Refactor `HabitEngine` to use ADK for its internal LLM reasoning.
- **Web Dashboard**: Enable the ADK Web interface for visual session debugging.

### Phase 3: Next-Gen Features
- **Remote Orchestration**: Support for Vertex AI Agent Engine for distributed auditing.
- **Self-Healing Specification**: Agents can propose `SPEC.md` updates when they detect architectural gaps during implementation.

## 3. Component Mapping (v0.1 -> v0.2)
| v0.1 Core | v0.2 Upgrade |
| :--- | :--- |
| `cli.py` -> `run_flow()` | `ADK.Orchestrator` |
| `StateAssessor.assess()` | `AuditorAgent.run()` |
| `DirectiveWriter.write()` | `CoderAgent.run()` |
| `RepoScanner` | `Tool: scan_repository` |
| `DocReader` | `Tool: read_docs` |
| `StateWriter` | `Tool: update_state` |

## 4. Breaking Changes
- **Internal API**: Any code directly importing `cli.py` or `assessor.py` will require updates to use the new `Agent` interfaces.
- **Environment**: Requirement for `google-adk` package in `pyproject.toml`.
- **CLI Commands**: `openagent` commands may be aliased or migrated to an `adk`-compatible pattern.

## 5. Backward Compatibility
- OpenAgent v0.2 MUST support existing Phase 1–7 repositories without modification to their `AGENT_CONTRACT.md`.
- The `memory/` directory and `.env` structure must remain compatible.

## 6. Success Criteria
- [ ] `uv run openagent audit` succeeds using ADK-based orchestration.
- [ ] Zero regressions in spec-drift detection accuracy.
- [ ] 0 failing / 0 skipped test floor maintained across all v0.1 tests.
- [ ] Directive generation quality remains equal or superior to v0.1.
