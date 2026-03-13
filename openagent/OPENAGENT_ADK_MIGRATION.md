# OpenAgent v0.2 ADK Migration Status

## Phase 1: Foundation

- [ ] Task 1.1: ADK Setup & Project Structure (CURRENT)
- [ ] Task 1.2: AuditorAgent Implementation
- [ ] Task 1.3: CoderAgent Implementation
- [ ] Task 1.4: SelfAuditorAgent Implementation
- [ ] Task 1.5: Tool Wrapping (RepoScanner, DocReader, StateWriter)
- [ ] Task 1.6: Orchestrator Migration (cli.py rewrite)
- [ ] Task 1.7: Integration Tests
- [ ] Task 1.8: POC Validation

## Current Status
✅ Task 1.1: In Progress (ADK Setup)

## Blockers
None yet.

## Notes
- v0.1 modules retained in `legacy/` for reference
- All new agents inherit from `base_agent.py`
- Configuration managed via `adk.json`
