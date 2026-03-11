# OpenAgent Constitution

## Core Philosophy: Spec-First Sovereignty
Code is a side effect of a well-defined specification. No implementation begins until the Constitution, Specification, and Plan are audited and locked.

## Governing Principles
1. **SOLID & Clean Code**: Composition over Inheritance. Interface Segregation.
2. **KISS Principle**: Match complexity to requirements — don't over-engineer.
3. **Observability & Auditability**: No print() statements. Use Loguru for logic and Rich for CLI. Every major decision captured in ADRs.
4. **Adaptive Tooling**: Use `uv` for reproducible dependency management.
5. **Systemic Fixes**: Look for automation opportunities to remove friction.

## Invariants & Hard Rules
1. **Test Floor Discipline**: 0 failing, 0 skipped tests. Non-negotiable. Skipped tests are tech debt, not accepted as passing.
2. **Scope Enforcement**: File changes are strictly bounded. Unlisted files are read-only. Scope creep must be explicitly allowed.
3. **Commit Gate**: OpenAgent never commits or pushes without explicit terminal `y` confirmation.
4. **Bootstrap Gate**: Repos without `AGENT_CONTRACT.md` produce gap reports instead of directives. OpenAgent delegates doc creation to the IDE coding agent.
