# ADR-002: Upgrading OpenAgent to Leverage Google ADK Foundation

## Status
Proposed

## Context
OpenAgent v0.1 was built as a proof-of-concept for spec-driven development. While successful, its monolithic architecture in `cli.py` and hardcoded agent logic in `assessor.py` make it difficult to extend for complex, multi-layered projects. Google's Agent Development Kit (ADK) provides a standardized, model-agnostic foundation for agent orchestration that directly addresses these scaling challenges.

## Decision
Upgrade the OpenAgent foundation to v0.2 by adopting Google ADK as its core orchestrator. This involves:
1. Migrating monolithic logic to specialized ADK `Agent` classes.
2. Replacing custom CLI flow control with ADK's `Orchestrator`.
3. Standardizing internal repository skills as ADK-accessible `@tools`.

## Rationale
- **Infrastructure Offload**: ADK handles the complexities of tool calling, model routing, and structured output validation, allowing OpenAgent to focus on its unique "Governance" value.
- **Multi-Agent Readiness**: ADK enables the vision of a "Collaborative Fleet" where multiple agents can verify work against the Constitution.
- **Ecosystem Alignment**: This positions OpenAgent within the broader Google AI ecosystem, easing future integration with Vertex AI Agent Engine.

## Consequences
- **Positive**: cleaner codebase, more robust parsing, lower maintenance on "plumbing" code, and a native path to web-based visual auditing.
- **Negative**: introduction of an external dependency (`google-adk`), breaking internal API changes, and initial refactoring overhead.

## Alternatives Considered
- **Keep v0.1 core**: Rejected. Monolith inhibits scaling and makes "multi-agent collaboration" a significant technical debt project.
- **Build custom SDK**: Rejected. "Reinventing the wheel" on agent orchestration logic that Google is already maintaining.
- **Pure ADK move**: Rejected. Losing OpenAgent's Constitution and spec-drift logic is a non-starter. v0.2 is an *upgrade*, not a *replacement*.
