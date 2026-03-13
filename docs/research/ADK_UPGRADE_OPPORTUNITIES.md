# ADK Upgrade Opportunities

## 1. Synergistic Components
| OpenAgent v0.1 Component | ADK Replacement/Enhancement | Leverage Point (ROI) |
| :--- | :--- | :--- |
| `openagent/cli.py` | ADK `Orchestrator` | **High**: Decouples logic; enables multi-agent scenarios. |
| `StateAssessor` | ADK `Agent` (Assessment Specialist) | **Medium**: Standardizes prompt management and model routing. |
| `DirectiveWriter` | ADK `Agent` (Directive Specialist) | **Medium**: Consistency in output; better tool integration. |
| `model_router.py` | ADK Model Routing | **Low**: Reduces custom boilerplate for model switching. |
| Custom function calls | ADK `@tool` decorated functions | **High**: Standardizes how code agents interact with the FS. |

## 2. New Capabilities from ADK
- **Multi-Agent Collaboration**: Use ADK to coordinate an "Auditor Agent" and a "Developer Agent" in a single session.
- **Web Interface**: Leverage `adk web` for a visual dashboard of repo state and habit history.
- **Deployment**: Native path to scaling OpenAgent to team-wide Vertex AI instances.
- **Model Agnosticism**: Easier testing against non-Gemini models via ADK's unified interface.

## 3. Preservation Areas (OpenAgent Custom Logic)
- **The Constitution**: ADK has no concept of a "Bill of Rights" for a repo. This stays.
- **Spec-Drift Auditor**: The specific logic that compares `SPEC.md` to AST scans.
- **Habit Engine**: The weighted decay history model is unique and highly valuable.
- **0-Fail Test Floor**: This is a policy layer; ADK provides the tools, OpenAgent provides the discipline.

## 4. Risk Assessment
- **Dependency Risk**: Moving to ADK introduces a dependency on the Google-maintained library.
- **Breaking Changes**: Refactoring `cli.py` to use ADK `Orchestrator` will be a significant breaking change for v0.1.
- **Migration Effort**: Need a clear path to ensure v0.1 repos (with `AGENT_CONTRACT.md`) continue to function.
