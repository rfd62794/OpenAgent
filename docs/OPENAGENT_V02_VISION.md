# OpenAgent v0.2 Vision: The ADK Foundation

## 1. Current State: OpenAgent v0.1
OpenAgent v0.1 is a successful implementation of "Spec-First" governance. It manages repositories by enforcing a Constitution, tracking state via `current.md`, and generating atomic directives. However, its internal orchestration is monolithic, its tool handling is ad-hoc, and it lacks a unified "Agent" abstraction.

## 2. Future State: OpenAgent v0.2
OpenAgent v0.2 leverages the **Google Agent Development Kit (ADK)** as its core engine. This upgrade transforms OpenAgent from a single script with sub-modules into a modular **Agentic Framework**.

- **Internal foundation**: The `cli.py` flow is replaced by an ADK `Orchestrator`.
- **Modular Agents**: The Auditor, Writer, and Habit Engine are refactored into specialized ADK `Agents`.
- **Standardized Skills**: Repository scanning, AST analysis, and state writing are exposed as ADK `@tools`.
- **Interactive Audits**: Native support for the ADK web interface for better visibility into spec-drift.

## 3. Why Upgrade?
- **Decoupling**: ADK allows us to separate the *logic* of development (the "What") from the *orchestration* of LLM calls (the "How").
- **Consistency**: By using a world-class SDK (ADK), we reduce maintenance on custom infrastructure and focus on our unique competitive advantage: **Governance**.
- **Multi-Agent Future**: ADK makes it trivial to run multiple specialized agents (e.g., a "Rust Expert Agent" and a "Python Architecture Agent") within the same OpenAgent session.

## 4. What Stays the Same?
The **OpenAgent Constitution** remains the supreme law. The spec-first discipline, the 0-fail test floor, and the requirement for atomic, verifiable directives are non-negotiable. ADK is the engine; the Constitution is the pilot.
