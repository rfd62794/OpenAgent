# ADR-003: Self-Governance Layer for OpenAgent v0.2

## Status
Proposed

## Context
OpenAgent v0.2 gains multi-agent capabilities via the Google ADK integration. While v0.1 focused on auditing *other* repositories, the next logical inflection point is **self-direction**: the framework must be capable of auditing and planning its own evolution to ensure long-term architectural integrity without constant human oversight.

## Decision
Implement a **Self-Auditor Agent** in v0.2 that is specifically tasked with the framework's own health. This agent will:
1. Analyze OpenAgent's own `current.md`, `SPEC.md`, and `CONSTITUTION.md`.
2. Detect architectural drift and "vibe-coding" within the OpenAgent v0.2 codebase itself.
3. Propose amendments to its own governance documents as new ADK capabilities are realized.
4. Generate the implementation plan and atomic directives for v0.3 features.

This enables v0.3 to be technically planned by OpenAgent v0.2, achieving a state of recursive self-improvement.

## Rationale
This is the strategic inflection point where OpenAgent transitions from a tool into a truly autonomous framework. By applying the "Assiduous Auditor" pattern to its own core logic, we ensure that v0.3 and beyond are built with the same level of architectural rigor that OpenAgent enforces on its targets.

## Consequences
- **Phase 1 Update**: Gains one additional critical task: "Implement SelfAuditorAgent".
- **Effort**: Approximately +3 hours of specialized prompt engineering and ADK Agent configuration.
- **ROI**: Enables fully autonomous upgrade cycles and decentralized framework maintenance starting v0.3.
- **Complexity**: Slightly increases the initial testing burden to prevent circular dependency loops during self-audits.
