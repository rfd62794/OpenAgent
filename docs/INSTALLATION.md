# Installation Guide

## Quick Install

```bash
pip install openagent-directive
```

## Alternative Installation Methods

### With UV (recommended)
```bash
uv add openagent-directive
```

### From Source
```bash
git clone https://github.com/openagent/openagent.git
cd openagent
uv install
```

## First Time Setup

After installation, run the init command to personalize your experience:

```bash
openagent init
```

This will:
- Ask 8 questions about your working style
- Create a SOUL.md file in your repository root
- Personalize all future directive generation

## Verify Installation

```bash
openagent --help
```

You should see the OpenAgent CLI with all available commands.

## Next Steps

See the [README](../README.md) for usage examples and getting started guide.
