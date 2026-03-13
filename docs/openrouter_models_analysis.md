# OpenRouter Model Landscape Analysis (v0.2 Prep)

This document provides a formal comparison of available LLMs on OpenRouter to guide cost-effective and high-quality model selection for OpenAgent agents.

## Executive Summary
OpenAgent v0.2+ has officially moved to **DeepSeek V3** as the **Sovereign Model**. It is the default engine for all agents due to its unmatched balance of frontier-level reasoning and extreme cost efficiency. Gemini 2.0 Flash is maintained as a high-speed fallback.

## Model Comparison Matrix (Prices per 1M Tokens)

| Model Category | Model ID | Input Cost | Output Cost | Context | Quality Tier |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary (Cost-Sync)** | `deepseek/deepseek-chat` | **$0.14** | **$0.28** | 64K | High (MoE) |
| **Secondary (Speed)** | `google/gemini-2.0-flash-001` | $0.10 | $0.40 | 128K | High |
| **Frontier (Standard)** | `openai/gpt-4o` | $2.50 | $10.00 | 128K | Supreme |
| **Frontier (Mini)** | `openai/gpt-4o-mini` | $0.15 | $0.60 | 128K | Medium-High |
| **Coding Specialist** | `anthropic/claude-3.5-sonnet` | $3.00 | $15.00 | 200K | Extreme |

## Critical Insights

### 1. The DeepSeek Advantage
DeepSeek V3 (Chat/Coder) provides frontier-level performance at ~1/10th the cost of GPT-4o. For recursive agentic tasks like self-auditing and code generation, this enables high-frequency iterations without prohibitive costs.

### 2. Gemini 3.1 Flash Lite (Future Roadmap)
Early benchmarks for Gemini 3.1 Lite suggest even lower costs ($0.075 input) with higher reasoning capabilities. This is a primary candidate for v0.3 "swarm" behaviors.

### 3. Context Window Strategy
While frontier models offer 1M+ contexts, our agent architecture uses **Tool Augmentation** (RepoScanner, DocReader) to maintain high performance within 64k-128k windows, further reducing token consumption.

## Recommendation for OpenAgent v0.2
- **AuditorAgent**: `deepseek/deepseek-chat` (Precision auditing)
- **CoderAgent**: `deepseek/deepseek-chat` (Robust code generation)
- **SelfAuditor**: `deepseek/deepseek-chat` (Structural analysis)

> [!NOTE]
> All model IDs are configured via `adk.json` and can be switched dynamically as OpenRouter prices evolve.
