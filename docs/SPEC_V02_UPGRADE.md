# OpenAgent v0.2 Upgrade Specification

## 1. Vision
Transform OpenAgent into a modular, ADK-powered governance framework that leverages multi-agent collaboration to eliminate context drift and "vibe-coding" at scale.

## 2. Upgrade Scope Breakdown

### Phase 1: Core ADK Integration (Foundational)
- **Integration Layer**: Initialize ADK `Orchestrator` to manage the `run_flow()` lifecycle.
- **Primary Agents**: Refactor `assessor.py` into `AuditorAgent` and `writer.py` into `CoderAgent`.
- **Self-Governance**: Implement a `SelfAuditorAgent` specifically for auditing OpenAgent v0.2's own code and tracking v0.3 planning.
- **Skill Export**: Wrap `RepoScanner`, `DocReader`, and `StateWriter` as ADK `@tools`.
- **Testing**: Establish integration tests using ADK's local execution mode.

### Phase 2: Enhanced Capabilities (Orchestration)
- **Multi-Agent Sessions**: Enable sessions where the `AuditorAgent` verifies the `CoderAgent`'s output against `SPEC.md` before user presentation.
- **Habit Integration**: Refactor `HabitEngine` as an asynchronous analyst agent that updates `habits.md` in the background.
- **Web Dashboard**: Expose the ADK web interface for visual session monitoring.

### Phase 3: Next-Gen Features (Scaling)
- **Dynamic Spec Generation**: Enable agents to propose architectural `SPEC.md` updates when implementing complex features.
- **Cloud Readiness**: Path to Vertex AI Agent Engine for distributed repository auditing.

## 3. Component Mapping
| v0.1 Module | v0.2 ADK Replacement | API Integration |
| :--- | :--- | :--- |
| `openagent/cli.py` | `adk.Orchestrator` | Control Loop |
| `assessor.py` | `AuditorAgent` (adk.Agent) | Structured Output (AssessmentResult) |
| `writer.py` | `CoderAgent` (adk.Agent) | Tool Usage (`RepoScanner`, `DocReader`) |
| `memory/` | `adk.Memory` / `StateStore` | Persistent Context |

## 4. Breaking Changes & Backward Compatibility
- **Breaking**: Direct imports of `StateAssessor` or `DirectiveWriter` will fail. Use the ADK Agent interfaces.
- **Compatibility**: The `AGENT_CONTRACT.md` and `docs/state/current.md` schemas will remain unchanged to prevent breaking v0.1 target repositories.
- **Fallback**: v0.1 modules will be kept in a `legacy/` namespace temporarily during the alpha phase.

## 5. Success Criteria
- [ ] Successful `openagent audit` run using ADK-based `AuditorAgent`.
- [ ] Zero regressions in the `68/0/0` test floor metric.
- [ ] ADK Web dashboard correctly displays the repository's functional hierarchy.
- [ ] 100% compliance with existing `CONSTITUTION.md` invariants.
