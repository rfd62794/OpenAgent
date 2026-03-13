# Phase 1 Quick Wins (OpenAgent v0.2)

## 1. High ROI Task: ADK Tool Wrapping
**Goal**: Wrap `RepoScanner` and `DocReader` as standardize ADK tools.
- **Benefit**: This immediately simplifies the Auditor and Coder agents by removing the need for manual file parsing logic within the LLM prompt.
- **POC**: Successful scan of the `OpenAgent` root repo triggered natively by an ADK agent.
- **Completable**: Week 1.

## 2. Quick Win: Automated Structured Output
**Goal**: Use ADK's native Pydantic validation for `AssessmentResult`.
- **Benefit**: Eliminates all regex-based parsing in `assessor.py`, significantly increasing system robustness.
- **Completable**: Week 1.

## 3. Quick Win: Session Debugger
**Goal**: Enable `adk web` for a standard audit session.
- **Benefit**: Provides an immediate visual boost for the Architect to inspect the agent's work-in-progress without reading raw terminal logs.
- **Completable**: Week 1.

## 4. Phase 1 Sprint Proof-of-Concept
A fully functional `adk run` command that:
1. Audits a repo using a spec-aware ADK `AuditorAgent`.
2. Proposes a directive via an ADK `CoderAgent`.
3. Self-corrects: The `SelfAuditorAgent` verifies the framework's own `current.md` is updated correctly.
4. Verifies context against `AGENT_CONTRACT.md`.
4. Updates `current.md` via standardized tool calling.
