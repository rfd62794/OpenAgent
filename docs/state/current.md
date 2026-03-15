# OpenAgent Current State

**Version**: 0.2 (Active Development)  
**Status**: MVP Phase - Strategic Advisor  
**Last Updated**: 2026-03-15

## What OpenAgent Is

OpenAgent is a **Strategic Repository Advisor** tool that helps developers understand their codebase and plan improvements.

It does NOT execute code or make autonomous changes. It analyzes, understands, and advises.

## Core Capabilities (MVP)

1. **Repository Inspection**
   - Comprehensive structure analysis
   - Code categorization and metrics
   - Documentation discovery
   - Git state assessment

2. **Strategic Understanding**
   - Identify architectural gaps
   - Assess code maturity
   - Document analysis
   - Blocker identification

3. **Planning & Recommendation**
   - Propose strategic next phases
   - Explain dependencies
   - Risk assessment
   - Success criteria definition

## Architecture (v0.2 - ADK-Based)

### Agents
- **RepositoryInspectorAgent**: Analyzes code structure and state
- **DocumentationAnalyzerAgent**: Understands project intent from docs
- **GapAnalyzerAgent**: Identifies architectural gaps
- **StrategicPlannerAgent**: Proposes next phases
- **SelfAuditorAgent**: Can audit any codebase (legacy)
- **DesignerAgent**: Can plan improvements (legacy)
- **TaskElaboratorAgent**: Can elaborate plans (legacy)
- **ExecutorAgent**: Can apply changes (out of MVP scope)
- **VerificationAgent**: Can verify changes (out of MVP scope)

### Framework
- Google ADK v1.27.0 for LLM orchestration
- OpenRouter for model routing
- Modular agent factory pattern
- Comprehensive logging and artifact storage

## Current Implementation Status

### Completed ✅
- [x] Core agent framework (ADK integration)
- [x] Repository inspection system
- [x] Multi-agent orchestration
- [x] Logging and artifact storage
- [x] CLI interface
- [x] Git integration
- [x] Documentation analysis

### In Progress 🚧
- [ ] Strategic planning output formatting
- [ ] Risk assessment refinement
- [ ] Documentation for "advisory mode"
- [ ] User consultation integration

### Future (Post-MVP) 🔮
- Autonomous execution mode
- Self-improvement loops
- Real-time monitoring
- Integration with OperatorGame

## Known Limitations (MVP)

- Does not modify code (by design)
- Advisory output only
- Requires human review of recommendations
- Limited to analyzing static state (not runtime)

## Next Phase: Phase B - Rust Integration

Once MVP stabilizes, focus on:
- Understanding Rust codebases
- PyO3 integration patterns
- Performance profiling advisory
- OperatorGame integration planning

## Architecture Decisions

See `docs/adr/` for detailed decisions:
- ADR-002: ADK Foundation Upgrade
- ADR-003: Self-Governance Layer
- ADR-004: Automatic Tool Wrapping
- [others...]

## How to Use OpenAgent

For developers wanting to understand their repo:
```bash
# Inspect repository
openagent inventory

# Generate strategic analysis
openagent analyze

# See current state
openagent status
```

Output is advisory. Review recommendations before taking action.
