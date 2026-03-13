# DesignerAgent & Granular Planning Layer
## Comprehensive Architecture Specification

**Version**: 1.0  
**Date**: March 12, 2026  
**Status**: Architecture Phase  
**Author**: Robert (Systemic Designer)  
**Purpose**: Enable OpenAgent to convert audit findings into executable, hierarchical development plans

---

## EXECUTIVE SUMMARY

The **DesignerAgent** is a meta-layer that sits between audit results and code execution. It transforms high-level assessment data into granular, dependency-aware roadmaps that can be executed by humans or CoderAgent.

### Problem Statement
- SelfAuditorAgent produces good analysis but lacks structure for execution
- CoderAgent generates directives but can't handle multi-phase planning
- No mechanism to break down large upgrades into atomic, sequenced tasks
- No dependency tracking between changes
- No gate criteria for phase validation

### Solution
A **DesignerAgent** that:
- Converts assessments into Goal → Phase → Milestone → Task hierarchies
- Tracks dependencies between tasks
- Defines gate criteria for each phase
- Estimates effort, risk, and resource requirements
- Outputs machine-readable roadmaps for execution

---

## PART 1: DATA MODEL HIERARCHY

### 1.1 Goal (Strategic Level)
**Purpose**: High-level strategic objective aligned with business/framework goals

```
Goal {
  goal_id: "goal_2025_001"
  title: "Enable Autonomous Planning Capability"
  description: "Framework can analyze itself and generate upgrade roadmaps"
  
  status: "in_progress" | "blocked" | "complete"
  priority: "critical" | "high" | "medium" | "low"
  
  success_criteria: [
    "SelfAuditorAgent produces framework analysis",
    "DesignerAgent generates priorities",
    "CoderAgent can execute against plan"
  ]
  
  related_phases: ["Phase 1", "Phase 2", "Phase 3"]
  owner: "string"
  timeline: "2-4 weeks"
}
```

**Examples for v0.3**:
- Goal 1: "Enable Multi-Agent Consensus"
- Goal 2: "Implement Dynamic Spec Generation"
- Goal 3: "Build Performance Monitoring Dashboard"

---

### 1.2 Phase (Planning Level)
**Purpose**: Logical grouping of work that can be validated at gates

```
Phase {
  phase_id: "phase_001"
  phase_number: 1
  title: "Foundation & Architecture Design"
  description: "Establish data models and architectural patterns"
  
  goal_id: "goal_2025_001"
  
  status: "planned" | "in_progress" | "blocked" | "complete"
  priority: 1  # Execution order
  
  timeline: {
    estimated_days: 5
    start_date: "2026-03-15"
    end_date: "2026-03-20"
  }
  
  milestones: ["MS-1.1", "MS-1.2", "MS-1.3"]
  
  entry_criteria: [
    "Goal requirements documented",
    "Team capacity allocated"
  ]
  
  exit_criteria: [
    "All milestones completed",
    "Design review passed",
    "No critical blockers"
  ]
  
  dependencies: []  # Which phases must complete first
  risk_level: "low" | "medium" | "high"
  risks: [
    "Design complexity underestimated",
    "Dependency conflicts"
  ]
  mitigation: [
    "Peer architecture review",
    "Early prototyping"
  ]
}
```

**v0.3 Phases** (Example):
- Phase 1: "Design & Specification" (2-3 days)
- Phase 2: "Data Model Implementation" (3-4 days)
- Phase 3: "Agent Integration" (4-5 days)
- Phase 4: "Testing & Validation" (2-3 days)
- Phase 5: "Deployment & Documentation" (2 days)

---

### 1.3 Milestone (Validation Point)
**Purpose**: Specific deliverable that validates phase progress; gate for advancement

```
Milestone {
  milestone_id: "ms_001_001"
  title: "Consensus Protocol Data Model Designed"
  description: "Complete Pydantic models for multi-agent consensus"
  
  phase_id: "phase_001"
  sequence: 1  # Order within phase
  
  status: "pending" | "in_progress" | "completed" | "blocked"
  
  deliverables: [
    "consensus_protocol.py with Pydantic models",
    "ADR documenting design decisions",
    "Architecture diagram (ASCII or image)"
  ]
  
  acceptance_criteria: [
    "Models pass schema validation",
    "All public methods documented",
    "Type hints on all parameters",
    "No circular dependencies"
  ]
  
  effort_estimate: {
    best_case_hours: 2,
    likely_hours: 3,
    worst_case_hours: 5
  }
  
  dependencies: ["MS-0.3"]  # Must complete first
  
  validation_method: "code_review" | "test_suite" | "integration_test"
  validator: "human_or_agent"
  
  risks: ["Scope creep", "Design conflicts"]
}
```

**v0.3 Milestones** (Example for Phase 1):
- MS-1.1: "Consensus Protocol Specification Complete"
- MS-1.2: "Framework Architecture Diagram Validated"
- MS-1.3: "Integration Points Identified"

---

### 1.4 Task (Execution Level)
**Purpose**: Atomic, completable unit of work (30 min - 4 hours)

```
Task {
  task_id: "task_001_001_001"
  title: "Create ConsensusProtocol Pydantic Model"
  description: "Define base data structure for multi-agent consensus voting"
  
  milestone_id: "ms_001_001"
  sequence: 1
  
  status: "pending" | "in_progress" | "in_review" | "completed" | "blocked"
  
  task_type: "code" | "test" | "design" | "docs" | "refactor" | "review"
  
  file_paths: [
    "src/models/consensus_protocol.py",
    "tests/test_consensus_protocol.py"
  ]
  
  description_detailed: """
  Implement ConsensusProtocol Pydantic model with:
  - VotingOption: enum of agent positions
  - AgentVote: individual vote + confidence score
  - ConsensusResult: aggregated voting outcome
  - ConsensusRound: tracks voting iteration
  
  Requirements:
  - Full type hints
  - Docstrings (Google style)
  - Validation rules (no negative confidence, etc.)
  - Default factories where needed
  """
  
  effort_estimate: {
    best_case_minutes: 30,
    likely_minutes: 60,
    worst_case_minutes: 120
  }
  
  dependencies: ["task_001_000_003"]  # Other tasks
  
  acceptance_criteria: [
    "Model imports cleanly",
    "All fields have type hints",
    "Pydantic validation works",
    "Example instantiation in docstring"
  ]
  
  test_requirements: {
    unit_tests: [
      "test_consensus_protocol_valid",
      "test_consensus_protocol_validation_errors",
      "test_consensus_result_aggregation"
    ],
    integration_tests: []
  },
  
  code_review_points: [
    "Naming clarity",
    "Validation rules completeness",
    "Docstring quality"
  ]
  
  risks: [
    "Model scope creep",
    "Unclear validation requirements"
  ]
  
  owner: "optional_person_or_agent"
}
```

**Task Types**:
- **code**: Implementation of features
- **test**: Writing test coverage
- **design**: Architecture/design documents
- **docs**: User-facing documentation
- **refactor**: Code quality improvements
- **review**: Design/code review gates

---

## PART 2: HIERARCHY RELATIONSHIPS

### 2.1 Goal → Phase Mapping

```
Goal (Strategic)
  ├─ Phase 1 (Planning)
  │   ├─ Milestone 1.1 (Validation)
  │   │   ├─ Task 1.1.1 (Execution)
  │   │   ├─ Task 1.1.2
  │   │   └─ Task 1.1.3
  │   ├─ Milestone 1.2
  │   │   ├─ Task 1.2.1
  │   │   └─ Task 1.2.2
  │
  ├─ Phase 2
  │   ├─ Milestone 2.1
  │   │   ├─ Task 2.1.1
  │   │   └─ Task 2.1.2
  │
  └─ Phase 3
      └─ Milestone 3.1
          └─ Task 3.1.1
```

### 2.2 Dependency Graph Example

```
Task 1.1.1 (Create Model)
    ↓
Task 1.1.2 (Write Tests) ← depends on 1.1.1
    ↓
Task 1.1.3 (Code Review) ← depends on 1.1.2
    ↓
Milestone 1.1 (Complete) ← depends on all tasks
    ↓
Task 1.2.1 (Integration) ← depends on MS-1.1
    ↓
Phase 1 (Validatable)
```

---

## PART 3: DESIGNER AGENT BEHAVIOR

### 3.1 Input: Assessment Result
```python
assessment = {
  "assessment_id": "assess_20260312_120000",
  "framework_health": "good",
  "is_spec_compliant": True,
  "spec_drift_findings": [
    {
      "severity": "medium",
      "finding": "Missing performance metrics",
      "recommendation": "Add monitoring dashboard"
    }
  ],
  "v03_recommended_features": [
    "Multi-agent consensus protocol",
    "Dynamic spec generation",
    "Performance monitoring"
  ]
}
```

### 3.2 Designer Agent Process

```
1. PARSE ASSESSMENT
   ├─ Extract recommended features
   ├─ Identify spec drift areas
   └─ Assess urgency/priority

2. CREATE GOALS (1-3 goals per assessment)
   ├─ Map features → strategic goals
   ├─ Set success criteria
   └─ Estimate timeline

3. DECOMPOSE INTO PHASES (3-5 phases per goal)
   ├─ Identify logical work groupings
   ├─ Set entry/exit criteria
   └─ Estimate phase duration

4. CREATE MILESTONES (2-4 per phase)
   ├─ Define deliverables
   ├─ Set acceptance criteria
   └─ Identify validation gates

5. GENERATE TASKS (2-4 per milestone)
   ├─ Break into atomic units
   ├─ Assign task types
   ├─ Set dependencies
   └─ Estimate effort

6. VALIDATE PLAN
   ├─ Check for circular dependencies
   ├─ Verify all tasks have owner/assignments
   ├─ Confirm gates are measurable
   └─ Calculate total effort

7. OUTPUT ROADMAP
   └─ JSON/YAML structure ready for CoderAgent or human execution
```

### 3.3 Designer Agent Output: Roadmap Structure

```json
{
  "roadmap_id": "roadmap_20260312_v03_consensus",
  "generated_at": "2026-03-12T12:00:00Z",
  "source_assessment": "assess_20260312_120000",
  
  "goals": [
    {
      "goal_id": "goal_2026_001",
      "title": "Enable Multi-Agent Consensus",
      "status": "planned",
      "phases": ["phase_001", "phase_002", "phase_003"]
    }
  ],
  
  "phases": [
    {
      "phase_id": "phase_001",
      "phase_number": 1,
      "title": "Design & Specification",
      "status": "pending",
      "milestones": ["ms_001_001", "ms_001_002"],
      "dependencies": [],
      "entry_criteria_met": true,
      "exit_criteria": ["All milestones complete", "Design review passed"]
    }
  ],
  
  "milestones": [
    {
      "milestone_id": "ms_001_001",
      "title": "Consensus Protocol Specified",
      "phase_id": "phase_001",
      "tasks": ["task_001_001_001", "task_001_001_002"],
      "acceptance_criteria": [...]
    }
  ],
  
  "tasks": [
    {
      "task_id": "task_001_001_001",
      "title": "Create ConsensusProtocol Model",
      "milestone_id": "ms_001_001",
      "task_type": "code",
      "effort_estimate_minutes": 60,
      "dependencies": [],
      "acceptance_criteria": [...]
    }
  ],
  
  "summary": {
    "total_goals": 1,
    "total_phases": 3,
    "total_milestones": 7,
    "total_tasks": 18,
    "estimated_effort_days": 5,
    "critical_path_days": 4,
    "risk_level": "medium"
  }
}
```

---

## PART 4: EXECUTION PATHS

### 4.1 Human-Driven Execution

```
Designer Agent outputs Roadmap
    ↓
Human reads Phase 1
    ↓
Human assigns developers to tasks
    ↓
Developers execute tasks following structure
    ↓
Human validates milestones at gates
    ↓
Human approves Phase 1 complete
    ↓
Proceed to Phase 2
```

### 4.2 Agent-Driven Execution (Future)

```
Designer Agent outputs Roadmap
    ↓
CoderAgent reads Phase 1
    ↓
CoderAgent generates code for each task
    ↓
ExecutorAgent applies changes
    ↓
VerificationAgent validates milestones
    ↓
Gate criteria met → Phase 2
```

### 4.3 Hybrid Execution (Recommended)

```
Designer Agent outputs Roadmap
    ↓
Human reviews plan, approves Phase 1
    ↓
CoderAgent executes Phase 1 tasks
    ↓
Human reviews code/changes
    ↓
ExecutorAgent applies approved changes
    ↓
VerificationAgent confirms no regressions
    ↓
Human approves Phase 1 complete
    ↓
Proceed to Phase 2
```

---

## PART 5: DESIGNER AGENT IMPLEMENTATION INTERFACE

### 5.1 Agent Input Specification

```python
class PlanningRequest:
  assessment: AssessmentResult  # From SelfAuditorAgent
  optimization_for: str  # "speed" | "quality" | "cost"
  max_phases: int  # Cap on phases (default 5)
  max_effort_days: int  # Budget constraint
  include_risk_analysis: bool
  include_effort_estimates: bool
```

### 5.2 Agent Output Specification

```python
class Roadmap:
  roadmap_id: str
  goals: List[Goal]
  phases: List[Phase]
  milestones: List[Milestone]
  tasks: List[Task]
  dependencies: Dict[str, List[str]]  # task_id → [dependent_ids]
  summary: RoadmapSummary
  validation_errors: List[str]
  is_executable: bool
```

### 5.3 Pydantic Model Locations

```
src/models/
├── planning/
│   ├── __init__.py
│   ├── goal.py           # Goal model
│   ├── phase.py          # Phase model
│   ├── milestone.py      # Milestone model
│   ├── task.py           # Task model
│   ├── roadmap.py        # Roadmap (collection)
│   ├── dependencies.py   # Dependency graph
│   └── criteria.py       # Gate/acceptance criteria
└── [existing models]
```

---

## PART 6: SYSTEM INTEGRATION POINTS

### 6.1 Pipeline Integration

```
[SelfAuditorAgent]
    ↓ (AssessmentResult)
[DesignerAgent] ← NEW
    ↓ (Roadmap)
[CoderAgent] (existing, now roadmap-aware)
    ↓ (Directives mapped to tasks)
[ExecutorAgent] (existing, task-aware execution)
    ↓ (Applied changes)
[VerificationAgent] (existing, milestone validation)
```

### 6.2 CLI Commands

```bash
# Generate plan from assessment
openagent plan --assessment assess_20260312_120000 --output roadmap.json

# Generate plan and review
openagent plan --self-audit --review

# Generate plan with constraints
openagent plan --max-phases 3 --max-effort-days 5

# Execute phase from roadmap
openagent execute-phase --roadmap roadmap.json --phase 1

# Track progress
openagent progress --roadmap roadmap.json
```

### 6.3 Storage & Persistence

```
docs/
├── roadmaps/
│   ├── roadmap_20260312_v03_consensus.json
│   ├── roadmap_20260312_v03_specs.json
│   └── roadmap_history.md
├── state/
│   └── current.md
└── assessments/
    └── [existing]
```

---

## PART 7: GATE CRITERIA & VALIDATION

### 7.1 Phase Gate Template

```
Phase Gate Checklist (Before Phase → Next Phase)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Phase: [Phase N] → [Phase N+1]
Gate Date: [Date]
Reviewer: [Human/Agent]

Entry Criteria (Phase N must have):
☐ All milestones completed
☐ All acceptance criteria met
☐ Code review approved
☐ Test coverage ≥ 80%
☐ No critical blockers

Exit Criteria (Before Phase N+1):
☐ Documentation updated
☐ Stakeholders notified
☐ Version bumped (if applicable)
☐ Changes merged to main branch
☐ Performance regression check passed

Risk Assessment:
  ☐ No new technical debt introduced
  ☐ Rollback plan documented
  ☐ Dependencies resolved

Sign-Off: [Signature/Approval]
```

### 7.2 Milestone Acceptance Criteria Validation

Each milestone must have:
- [ ] Specific, measurable criteria
- [ ] Owner assigned
- [ ] Validation method defined
- [ ] Pass/fail conditions clear
- [ ] Estimated effort tracked

---

## PART 8: DESIGNER AGENT PROMPTING STRATEGY

### 8.1 System Prompt Template

```
You are DesignerAgent, a master systems architect specializing in 
decomposing complex improvement goals into executable roadmaps.

Given a framework assessment, you will:

1. Identify 1-3 strategic Goals that address the top recommendations
2. For each Goal, create 3-5 sequential Phases with clear entry/exit gates
3. For each Phase, define 2-4 Milestones with specific deliverables
4. For each Milestone, generate 2-4 atomic Tasks
5. Map all dependencies and estimate effort
6. Validate the plan for circular dependencies and feasibility
7. Output a machine-readable Roadmap in JSON

Your plan must be:
- GRANULAR: Tasks are 30min-4hrs each
- SEQUENTIAL: Dependencies are explicit
- VALIDATABLE: Every gate has measurable criteria
- REALISTIC: Effort estimates include uncertainty ranges
- COMPLETABLE: Tasks don't have scope creep

Return ONLY valid JSON matching the Roadmap schema.
```

### 8.2 Input Prompt Example

```
Framework Assessment:
- Health: Good
- Top recommendations:
  1. Multi-agent consensus protocol
  2. Dynamic spec generation
  3. Performance monitoring

Constraints:
- Max 5 phases
- Max 7 days effort
- Cost-optimized (use existing agents)

Generate a Roadmap for implementing multi-agent consensus.
```

---

## PART 9: SUCCESS METRICS

### 9.1 Designer Agent Quality Metrics

```
✓ Plan Completeness:
  - 100% of recommendations mapped to Goals
  - 100% of tasks have acceptance criteria
  - 0 tasks with ambiguous scope

✓ Plan Executability:
  - All dependencies are resolvable (no cycles)
  - Effort estimates within ±20% accuracy
  - All gate criteria are measurable

✓ Plan Realism:
  - Effort estimates include 30% buffer
  - Phase boundaries are clean (no task spans phases)
  - Dependencies don't exceed 3 levels deep

✓ Plan Clarity:
  - Every task title is <10 words
  - Every milestone has 2-4 tasks
  - Every phase has clear entry/exit
```

### 9.2 Roadmap Validation Checklist

Before outputting a roadmap:
- [ ] No circular dependencies
- [ ] All tasks assigned to milestones
- [ ] All milestones assigned to phases
- [ ] All phases assigned to goals
- [ ] All gates have criteria
- [ ] Effort estimates reasonable
- [ ] Risk assessment complete
- [ ] JSON validates against schema

---

## PART 10: FUTURE EXTENSIONS

### 10.1 Adaptive Planning
- Designer Agent monitors execution progress
- Adjusts remaining phases based on actual effort
- Triggers re-planning if significant variance detected

### 10.2 Parallel Execution
- Identify task parallelization opportunities
- Mark tasks as "can run concurrently"
- Reduce critical path

### 10.3 Risk-Driven Planning
- Prioritize high-risk tasks early (fail fast)
- Allocate more buffer to uncertain work
- Build in validation gates at risky transitions

### 10.4 Cost Optimization
- Estimate token costs per phase
- Optimize model selection (Gemini for cheap phases, GPT-4 for complex ones)
- Suggest cost-saving task reordering

---

## SUMMARY

**DesignerAgent** bridges the gap between strategic assessment and tactical execution.

It transforms:
```
"Framework needs multi-agent consensus" (high-level insight)
    ↓↓↓ DesignerAgent ↓↓↓
"Phase 1, Milestone 1, Task 1: Create ConsensusVote Pydantic model
 with 3 acceptance criteria, 60 min estimated, depends on nothing,
 validated by unit tests" (executable spec)
```

This roadmap is then passed to:
- **Humans** who follow the plan step-by-step
- **CoderAgent** who generates code for each task
- **ExecutorAgent** who applies changes task-by-task
- **VerificationAgent** who validates milestones

The entire system becomes **transparent, auditable, and self-governing**.

---

**Next Step**: Implement DesignerAgent following this specification.
