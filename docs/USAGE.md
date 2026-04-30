# Usage Guide

## Basic Workflow

### 1. Personalize Your Experience
```bash
openagent init
```
Answer 8 questions about your working style to create your SOUL.md profile.

### 2. Analyze Your Repository
```bash
openagent analyze
```
Get strategic recommendations personalized to your working style.

### 3. Check Repository Structure
```bash
openagent inventory
```
Understand your codebase organization and identify issues.

## Advanced Usage

### Context-Aware Analysis
```bash
openagent analyze --context "Preparing for v2.0 release"
```

### Deep Analysis
```bash
openagent analyze --deep
```
Slower but more thorough analysis.

### Output to File
```bash
openagent analyze --output analysis.json
```

## Commands Reference

### `openagent init`
Initialize your architect soul profile with an 8-question interview.

### `openagent analyze`
Generate strategic analysis of your repository.
- `--context TEXT`: User context about project goals
- `--output PATH`: Output file for results
- `--deep`: Run deep analysis (slow but thorough)

### `openagent inventory`
Analyze repository structure and identify issues.
- `--output PATH`: Output file for results
- `--fix`: Show fix commands

### `openagent status`
Show OpenAgent status and configuration.

### `openagent health`
Run system health check and diagnostics.

### `openagent costs`
Show LLM usage and costs.

## SOUL.md Personalization

The SOUL.md file created by `openagent init` contains:
- Your name and preferred languages
- Your relationship with coding agents
- Your non-negotiable development principles
- Your scope discipline preferences
- Your definition of good directives
- What annoys you in agent output
- Your active projects

This profile shapes all future directive generation to match your voice and preferences.

## Examples

### Solo Developer Workflow
```bash
# Setup
openagent init

# Daily analysis
openagent analyze

# Check on specific issues
openagent inventory --fix
```

### Team Workflow
```bash
# Team setup
openagent init

# Before sprint planning
openagent analyze --context "Sprint planning"

# Technical debt assessment
openagent analyze --deep --output tech_debt.json
```

## Tips

1. **Run `openagent init` first** - Personalization dramatically improves results
2. **Use context** - Tell OpenAgent what you're working on for better recommendations
3. **Check inventory** - Use `openagent inventory --fix` to get specific improvement commands
4. **Monitor costs** - Use `openagent costs` to track LLM usage
5. **Deep analysis sparingly** - `--deep` is thorough but slow
