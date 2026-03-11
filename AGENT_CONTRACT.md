# AGENT_CONTRACT
version: 1.0
repo: OpenAgent
updated: 2026-03-10

## STRUCTURE
# Maps directory paths to purpose
docs/adr/        : Architectural decisions. Locked after merge. Numbered sequentially.
docs/sdd/        : System design documents. One per major system or subsystem.
docs/phases/     : Completed phase summaries. Archival — never edited after creation.
docs/state/      : current.md only. Always current. Updated by OpenAgent each session.
tests/           : All test files. pytest convention. 0 failing 0 skipped invariant.

## FILE_REGISTRY
# path | purpose | writer (human/agent/both) | frequency
docs/state/current.md      | Project state    | both   | every session
docs/adr/ADR-NNN.md        | Decision record  | human  | on decision
docs/phases/phase_NN_*.md  | Phase summary    | agent  | on phase complete
AGENT_CONTRACT.md          | This file        | human  | on structural change

## STATE_SCHEMA
# Defines required fields in docs/state/current.md
# See §5.3 of OpenAgent SDD for full schema
required: [updated, agent, phase, test_floor, what_is_built, what_is_next, open_questions]

## INVARIANTS
test_floor: 0 failing, 0 skipped — enforced by OpenAgent on every run
scope: directives must list explicit file scope — no implicit file modification
phases: no phase begins without passing test floor from previous phase
