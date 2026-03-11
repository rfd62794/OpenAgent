# Current State Schema

The `docs/state/current.md` file MUST contain exactly these fields:

- **updated**: YYYY-MM-DD (e.g., 2026-03-10)
- **agent**: Agent Name and Version (e.g., OpenAgent v0.1)
- **phase**: The current phase (e.g., Phase 1)
- **test_floor**: The current known test floor (e.g., 40 passing, 0 failing, 0 skipped)
- **what_is_built**: 2-3 sentences summarizing what has been built so far.
- **what_is_next**: A single succinct sentence describing the intent of the next phase.
- **open_questions**: A list of unresolved questions. Use `- None` if empty.
- **recent_decisions**: A list of recent architectural decisions. Use `- None` if empty.
- **directive_generated** (Optional): YYYY-MM-DD HH:MM (e.g., 2026-03-10 23:58)
