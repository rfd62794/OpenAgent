# Architect Global Habits
# OpenAgent injects this file into every directive generation run.
# Human-editable. Update as working patterns evolve.
# Last updated: 2026-03-11

## Core Philosophy

- Intent-driven architecture: a correct implementation of a flawed plan is a failure.
  Extract the primary Goal and Why before scoping any work.
- Prefer the systemic fix over the manual patch. If a fix needs to be applied
  manually every session, the system has a design gap.
- KISS: if a requirement does not serve the core mission, discard it before
  it reaches the coding phase. Feature creep is caught at directive time, not after.
- No prescriptive coding: directives define requirements and scope.
  The coding agent proposes implementation unless the stack is a hard constraint.

## Context Discipline

- One directive = one concern. Never scope a directive to "implement Phase X" —
  scope it to a specific module or tightly bounded set of functions.
- Phase hierarchy: Goal > Plan > Phase > Task > Step.
  If a directive cannot be mapped to this hierarchy, it is underspecified.
- If stated intent is circular or contradictory, flag it as drift before generating.
  A drifting directive wastes a coding agent turn and a model call.

## Quality Gates

- Test floor is a hard invariant. Every directive must include a test floor
  check as its first instruction and a passing floor as its completion gate.
- Spec before implementation. No system is built without a passing test and
  a locked signature. Vibe-coding produces rework.
- Evidence over assumption. Verify actual codebase state before making
  architectural claims. The assessor exists to prevent assumption-driven directives.

## Directive Format Habits

- Every directive opens with a pre-flight: run pytest, report result, stop if failing.
- Scope table: what files change, what files are read-only. Both lists required.
- Test anchors listed by name before implementation begins.
- Completion gate is explicit: "pytest passes with N tests, 0 failures" is valid.
  "looks good" is not.

## Project Ecosystem Notes

- OpenAgent is part of a broader ecosystem: rpgCore, OperatorGame, LifeOS,
  rfditservices.com. Look for patterns that transfer across projects.
- Deployment pipeline discipline (learned from OperatorGame) is a transferable
  skill — document it, don't just use it.
- ADRs and SDDs are the canonical source of truth. If a decision is not in an
  ADR, it is not a decision — it is an assumption.
