# OpenAgent v0.2

**A Strategic Repository Advisor for Developers**

OpenAgent analyzes your codebase and proposes clear, strategic improvements.

## What It Does

OpenAgent reads your repository and tells you:
- What you've built and how it's organized
- What your documentation says vs. what exists
- Where the gaps and blockers are
- What strategic improvements make sense next

It does NOT execute code. It advises.

## Quick Start
```bash
# Inspect your repository
cd /path/to/your/repo
openagent inventory

# Get strategic analysis
openagent analyze

# View recommendations
cat logs/strategic_plan.md
```

## Use Cases

- **Understand a complex codebase** you inherited
- **Plan the next phase** of development
- **Identify architectural gaps** before they grow
- **Assess code maturity** and readiness
- **Find blockers** preventing progress

## Architecture

OpenAgent is built on Google ADK with a fleet of specialized agents:

- **Inspector**: Reads repository structure
- **Analyzer**: Understands documentation and intent
- **Planner**: Proposes strategic next steps
- **Advisor**: Presents recommendations clearly

See `docs/` for architectural details.

## License
MIT
