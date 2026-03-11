# Agentic Pattern Harvest — OpenAgent Phase 3 Reference

This document outlines agentic, prompt, model routing, and swarm logic patterns harvested from local repositories (`rpgCore`, `LDLA`) to inform the design of OpenAgent Phase 3 (Memory + StateWriter).

---

## 1. Swarm Coordination & Task Delegation

### Pattern 1.1: The Coordinator & Capability Registry (`rpgCore`)
**Location**: `C:\Github\rpgCore\src\tools\apj\agents\agent_swarm.py`
Instead of distinct agent objects operating completely independently, the swarm is instantiated with a dictionary of `AgentCapability` objects. 
- Each capability explicitly lists string abilities (`analyze_codebase`, `run_tests`), dependencies (`AgentRole.CODER`), and output formats.
- A **Coordinator Agent** (using `pydantic_ai`) is fed the user prompt plus the literal JSON dump of available agents.
- The Coordinator replies with a JSON assignment plan (e.g., "Agent X does task A, Agent Y does task B").

### Pattern 1.2: Weighted Semantic Round-Robin Bidding (`LDLA`)
**Location**: `C:\Github\LDLA\src\ldla\swarm\routing.py`
Instead of a single coordinator deciding the whole plan pre-computation, agents dynamically "bid" for the next speaking slot around a shared blackboard.
- **Selection Formula**: `Score = (Relevance * 0.7) + (Fairness * 0.3)`
- **Relevance**: Agent calculates internally how applicable their role is to the current blackboard state.
- **Fairness**: Solves agent starvation. Measured by decay since last execution (`idle_seconds / 60.0`).
- This allows a fluid conversational swarm where an "Auditor" can dynamically jump in if a "Coder" makes a mistake.

---

## 2. Memory & Shared State

### Pattern 2.1: The Blackboard (Nervous System) (`LDLA`)
**Location**: `C:\Github\LDLA\src\ldla\swarm\state.py`
A thread-safe `SwarmState` singleton (`RLock`) acts as the single source of truth for all agents. Instead of passing massive context windows around, agents pull only what they need and write back to the board.
- **Agent Trackers**: Status of every agent (idle, working, error).
- **Session Trackers**: Pending tasks, completed tasks, active sandbox paths.
- **Knowledge Board**: Arbitrary KV store (`data_quality_score`, `evolution_status`) updated dynamically.
- **Metrics/Lineage**: Rehydrates lineage from disk to maintain generation counts between execution runs.

---

## 3. Model Routing & Fallback Strategies

### Pattern 3.1: Layered Fallback Escalation (`rpgCore`)
**Location**: `C:\Github\rpgCore\src\tools\apj\agents\model_router.py`
**Location**: `C:\Github\rpgCore\docs\ADJ_SYSTEM_LAYERS.md`
A routing policy that protects against API outages and cost overruns by executing tasks locally first when possible.
- **Layer 1 & 2**: Instant file reads + Local python analysis (FREE).
- **Layer 3**: Local LLMs (Ollama + `llama3.2:3b` / `qwen2.5`) (FREE).
- **Layer 4**: Remote OpenRouter APIs (`gemini-flash-1.5`, `llama-3.1-70b-instruct`) executed only for complex reasoning or if L3 fails.
- Maps `task_type` to `RoutingDecision` (Local, Remote, Refuse). For example, code execution is REMOTE, memory summarization is LOCAL.

### Pattern 3.2: Budgeting & Rate-Limit Tracking (`rpgCore`)
**Location**: `C:\Github\rpgCore\src\tools\apj\agents\model_router.py`
Manages token economy intrinsically.
- **AccountRateLimitState**: Tracks daily requests and RPM. Resets states via `datetime.now()` delta comparisons.
- **BudgetState**: Tracks tokens consumed per session and per day.
- Implements `daily_soft_limit` (warns) and `session_hard_limit` (refuses remote calls, returns safe fallback).

---

## 4. Prompt Construction & Structure

### Pattern 4.1: The Strict JSON Instruction Template (`rpgCore`)
**Location**: `C:\Github\rpgCore\docs\agents\ARCHIVE\prompts\coordinator_system.md`
To force structured LLM outputs, the prompt defines a multi-layered barrier against hallucinations:
- **Rule Block**: Defines limits.
- **Structure Block**: Explicit JSON skeleton with comments mapping expected values (`"priority": "HIGH/MEDIUM/LOW"`).
- **One-Shot Example Block**: Minimal valid output.
- **Syntax Checklist**: Visual checks the model must implicitly obey (`✅ All strings use double quotes`).
- **Post-Script Threat**: "OUTPUT ONLY JSON - no explanations... Any syntax errors will cause validation failure."
- *(Combined with heavy regex extraction logic in `agent_swarm.py` to scrub markdown fences safely).*

### Pattern 4.2: The Minimalist Sovereign Prompt (`LDLA`)
**Location**: `C:\Github\LDLA\data\prompts\base_system.md`
System identity constraints.
- Employs strict "Operating Principles" (SOLID, No "Placeholder" Code, Observability via Loguru, Security limitations).
- Establishes identity boundary: "You are Proprietary Software developed by the User. You are NOT a generic AI."
- Extremely modular, injects specific technical stack requirements (e.g. `uv`, `pydantic v2`, `pytest` only).
