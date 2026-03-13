# OpenAgent v0.1 -> v0.2 Upgrade Roadmap

## Phase 1: Foundation (The Bridge) — 1-2 Weeks
**Goal**: Integrate ADK core and refactor primary single-agent orchestration.
- **Task 1.1**: Install `google-adk` and configure model routing.
- **Task 1.2**: Refactor `assessor.py` into a specialized ADK `AuditorAgent`.
- **Task 1.3**: Refactor `writer.py` into a specialized ADK `CoderAgent`.
- **Task 1.4**: Re-implement `cli.py` flow using `adk.Orchestrator`.
- **Task 1.5**: Implement `SelfAuditorAgent` for recursive self-governance.
- **Milestone**: Successful `openagent audit` run using the new ADK core and self-audit confirmation.

## Phase 2: Enhancement (The Fleet) — 2-3 Weeks
**Goal**: Implement multi-agent collaboration and UI observability.
- **Task 2.1**: Implement Collaborative Consensus: `AuditorAgent` must review and approve `CoderAgent` proposals.
- **Task 2.2**: Integrate `HabitEngine` as an analyst skill that updates context in real-time.
- **Task 2.3**: Enable ADK Web Dashboard for live session inspection.
- **Milestone**: 100% of directives passing automated constitutional review.

## Phase 3: Scaling (The Architect) — 3+ Weeks
**Goal**: Performance optimization and cloud-native features.
- **Task 3.1**: Memory optimization for deep AST trees.
- **Task 3.2**: Integration with Vertex AI Agent Engine for distributed audits.
- **Task 3.3**: General availability release of v0.2.
- **Milestone**: Stable release with 0 reported regressions from v0.1.

## Success Criteria
- **Quality**: No decrease in directive precision or constitutional alignment.
- **Performance**: Audit cycle latency remains within 10% of v0.1 baseline.
- **Compatibility**: All v0.1 repositories function without contract modification.
