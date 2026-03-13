# ADK Capability Map

## 1. Core Capabilities
- **Modular Orchestration**: Standardized framework for defining agents and their interactions.
- **Model Agnostic**: Supports Gemini (optimized) but can route to other LLMs.
- **Tooling First**: First-class support for function-calling via decorators.
- **Multi-Agent Systems**: Native abstractions for agent-to-agent communication and collaboration.
- **Lifecycle Management**: Standardized commands for project creation (`adk create`), local execution (`adk run`), and debugging (`adk web`).
- **Deployment Ready**: Out-of-the-box support for Vertex AI Agent Engine and Cloud Run.

## 2. API Surface Area
- **CLI**: `adk create`, `adk run`, `adk web`, `adk deploy`.
- **Python SDK**:
    - `Agent` class for defining behavior and instructions.
    - `@tool` decorator for function registration.
    - Model configuration and routing.
    - Session and state management.

## 3. Integration Opportunities for OpenAgent
- **Foundation Layer**: Use ADK's `Agent` and `Orchestrator` classes to replace OpenAgent's custom agent handling (if any).
- **Tool management**: Leverage ADK's tool decorators to standardize how OpenAgent's internal skills are exposed.
- **Model Routing**: Replace custom model routing with ADK's standardized interface.
- **CLI Enhancement**: Merge `openagent` commands into a unified `adk`-like interface or leverage ADK's `run` capabilities.

## 4. Gaps (OpenAgent's Unique Value)
- **Spec-First Governance**: ADK lacks the `SPEC.md` alignment enforcement (Constitution).
- **Drift Detection**: ADK does not automatically audit code against a specification.
- **Habit Inference**: OpenAgent's weighted memory store and directive history are unique.
- **Test Floor Discipline**: ADK is about implementation; OpenAgent is about the *governance* of that implementation (0 fail/skip floor).
- **Assiduous Auditor**: The loop that prevents "vibe-coding" by generating gap reports and atomic directives.
