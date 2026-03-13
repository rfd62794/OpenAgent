# OpenAgent v0.2 Vision: The ADK Foundation

## 1. Vision Statement
OpenAgent v0.2 is the transformation of a monolithic spec-driven tool into a modular, multi-agent framework. By adopting Google's Agent Development Kit (ADK) as its core engine, OpenAgent v0.2 enhances its orchestration capabilities, standardizes its tool interfaces, and enables cross-agent collaboration, all while maintaining its founding commitment to Spec-First sovereignty and Constitutional governance.

## 2. Why Upgrade?
The upgrade to v0.2 solves three critical architectural bottlenecks:
- **Monolithic Tight-Coupling**: Current logic in `cli.py` makes it difficult to add specialized expert agents. ADK's `Orchestrator` provides the decoupling needed for scaling.
- **Parsing Fragility**: Raw string-to-JSON parsing in `assessor.py` is unstable. ADK's native support for structured output validation makes assessments deterministic.
- **Tooling Isolation**: v0.1 re-invents function calling. v0.2 leverages ADK's `@tool` decorators, making OpenAgent's core "skills" (scan, read, write) available to any agent in the ecosystem.

## 3. Future State (v0.2)
- **Modular Agents**: The Auditor, Coder, and Habit Engine become specialized ADK Agents.
- **Collaborative Flow**: Sessions can involve multiple agents working together (e.g., Coder generates a directive, Auditor signs off against `SPEC.md`).
- **Standard SDK usage**: Reduction in custom infrastructure maintenance.

## 4. What Stays the Same?
The **Foundation Protocol** remains unchanged:
- **The Constitution**: Repository governance remains the supreme law.
- **Spec-First Discipline**: No code is written without an approved specification.
- **The 0-Fail Floor**: Non-negotiable test floor enforcement (68/0/0 or higher).
- **Atomic Directives**: Every change must be atomic, verifiable, and logged in `current.md`.
