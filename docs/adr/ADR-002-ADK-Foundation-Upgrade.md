# ADR-002: Upgrading OpenAgent to Leverage Google ADK

## Status
Proposed

## Context
OpenAgent v0.1 has proven the value of spec-driven development and constitutional governance. However, the current architecture is monolithic and difficult to extend for multi-agent or remote scenarios. Google's Agent Development Kit (ADK) provides a standardized, model-agnostic framework for building and orchestrating agents, which directly overlaps with OpenAgent's infrastructure needs.

## Decision
Upgrade OpenAgent v0.2 to use Google ADK as its foundational engine for:
1. **Agent Definitions**: Replace custom classes with ADK `Agent` abstractions.
2. **Orchestration**: Use ADK's `Orchestrator` to manage the lifecycle of an audit/development session.
3. **Tool Management**: Standardize skeletal "skills" (scan, read, write) as ADK `@tools`.

We will keep OpenAgent's signature value-adds:
- **The Constitution**: Governing principles for repository management.
- **Spec-Drift Auditor**: The unique logic for validating code against `SPEC.md`.
- **Habit Inference**: The weighted history engine.

## Rationale
- **Development Velocity**: ADK removes the need to maintain custom model routing and tool-calling boilerplate.
- **Extensibility**: ADK's multi-agent patterns enable future growth into specialized expert agents (e.g., Security, QA, Frontend).
- **Standardization**: Aligning with a Google-maintained framework positions OpenAgent as a professional, scalable tool rather than a custom script.
- **Ecosystem Compatibility**: Eases future integration with Vertex AI and other cloud-agent services.

## Consequences
- **Positive**: cleaner codebase, more modular architecture, natively supports web-based debugging, easier multi-model testing.
- **Negative**: introduces an external dependency, requires significant refactor of `cli.py`, learning curve for existing contributors.

## Alternatives Considered
1. **Maintain v0.1**: Rejected. Monolithic architecture inhibits the vision of a "Collaborative Agent Fleet".
2. **Build Custom Orchestrator**: Rejected. Reinventing the wheel on agent-to-agent communication logic.
3. **Hard Fork ADK**: Rejected. Losing the benefit of upstream fixes and ecosystem compatibility.
