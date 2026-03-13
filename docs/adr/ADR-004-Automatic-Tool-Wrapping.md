# ADR-004: Automatic Tool Wrapping Pattern in ADK v1.27.0

## Status
Proposed

## Context
Initial implementation attempts in OpenAgent v0.2 used a `@tool` decorator pattern which caused `ImportError` in ADK v1.27.0. The framework has shifted toward Automatic Function Inferencing.

## Decision
Adopt the **Headlong** strategy for tool definition:
1. Define tools as standard Python functions.
2. Use **Google-style docstrings** for schema generation (Args: and Returns: sections).
3. Use **type hints** for parameter schema generation.
4. Inject `tool_context: ToolContext` for state-mutating operations.
5. Register tools by passing function references directly to `Agent(tools=[...])`.

## Rationale
- Standardizes tool definition without proprietary decorators.
- Better integration with Pydantic for complex types.
- Aligns with ADK v1.27.0 architecture and reduces dependency on internal utility modules.

## Consequences
- All existing tools in `src/tools/` must be refactored to remove `@tool`.
- Unit tests must be updated to verify standard function calls.
- `adk.json` tool references must point to the fully qualified function name.
