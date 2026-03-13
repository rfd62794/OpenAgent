# ADK Upgrade Opportunities & Synergy Analysis

## 1. Component Synergy Map

| Component | Action | ADK Replacement/Enhancement | ROI |
| :--- | :--- | :--- | :--- |
| `cli.py` Lifecycle | **Replace** | `adk.Orchestrator` | **High**: Decouples logic from UI; enables multi-agent flow. |
| `StateAssessor` | **Refactor** | `adk.Agent` (Auditor) | **High**: Native schema validation replaces regex parsing. |
| `DirectiveWriter` | **Refactor** | `adk.Agent` (Implementer) | **Medium**: Better tool integration for FS operations. |
| `RepoScanner` | **Enhance** | `adk.Tool` set | **High**: Allows any agent to "call" a scan on-demand. |
| `HabitEngine` | **Enhance** | `adk.Agent` (Analyst) | **Medium**: Standardizes how habits are inferred. |

## 2. Synergy Analysis (ROI)
The primary ROI of this upgrade is **Orchestration Scalability**. By moving to ADK, we can implement "Phase 2" features like "Audit-Before-Implementation" sessions where two agents verify a plan before execution, significantly reducing the chance of "vibe-coding" or spec drift.

## 3. Risk Assessment
- **Integration Friction**: Refactoring the core `run_flow()` in `cli.py` is a high-risk operation that could break existing deployment scripts.
- **Dependency Risk**: Introducing `google-adk` adds significant external weight to the framework.
- **Breaking Changes**: The `AssessmentResult` and `Directive` formats may drift during the transition to ADK structured outputs.

## 4. Effort Estimates
- **Foundation (Core ADK)**: 6 hours (Setup, shim creation, basic `Agent` classes).
- **Assessor Refactor**: 4 hours (Migrating prompts to ADK `AuditorAgent`).
- **Tool Export**: 3 hours (Wrapping `RepoScanner`, `DocReader`, `StateWriter`).
- **Orchestration Migration**: 8 hours (Total rewrite of `cli.py` flow).
- **Validation & Compatibility**: 4 hours (Ensuring v0.1 projects still work).
