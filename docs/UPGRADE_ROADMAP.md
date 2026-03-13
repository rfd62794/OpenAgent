# OpenAgent v0.2 Upgrade Roadmap

## Phase 1: Foundation (Sprint 1 — "The Bridge")
**Goal**: Establish the ADK orchestration core and refactor primary agents.
- **W1.1**: Install `google-adk` and create foundational `Agent` classes for Auditor and Coder.
- **W1.2**: Refactor `cli.py` to use ADK `Orchestrator` for the main audit loop.
- **W1.3**: Export repository scanning and state writing as ADK `@tools`.
- **W1.4**: Validate backward compatibility with v0.1 `AGENT_CONTRACT.md`.
- **Deliverable**: OpenAgent v0.2-alpha.

## Phase 2: Enhancement (Sprint 2 — "The Fleet")
**Goal**: Implement multi-agent collaboration and habit integration.
- **W2.1**: Implement "Collaborative Consensus": Auditor agent must sign off on Coder agent's directive.
- **W2.2**: Integrate `HabitEngine` results directly into the Orchestrator's prompt context.
- **W2.3**: Enable ADK Web interface for session visualization and debugging.
- **Deliverable**: OpenAgent v0.2-beta.

## Phase 3: Polish & Scale (Sprint 3 — "The Architect")
**Goal**: Production hardening and cloud readiness.
- **W3.1**: Performance benchmarking: Audit cycles < 2s for 100-file repos.
- **W3.2**: Vertex AI Agent Engine integration for distributed audits.
- **W3.3**: Final documentation and stable v0.2 release.
- **Deliverable**: OpenAgent v0.2 (Stable).
