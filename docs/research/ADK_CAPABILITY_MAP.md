# ADK Capability Map

## 1. Core Functions & Capabilities
Google's Agent Development Kit (ADK) is a modular framework for building and orchestrating autonomous agents. Its primary capabilities include:
- **Defined Abstractions**: Native `Agent`, `Tool`, and `Orchestrator` base classes that standardize how logic is encapsulated.
- **Model Routing**: Native support for Gemini and Vertex AI with built-in retry logic and structured output validation.
- **Function Calling**: Streamlined `@tool` decorators that handle schema generation and injection automatically.
- **Multi-Agent Coordination**: Native support for "Agent Fleets" where multiple specialized agents communicate via a shared context.
- **Lifecycle Commands**: Standardized development commands like `adk create`, `adk run`, and `adk web` for local prototyping.

## 2. API Surface Area
- **`adk.Agent`**: The primary unit of intelligence. Manages instructions, model selection, and tool access.
- **`adk.Tool`**: Wrappers for external functions, handling parameter validation and documentation.
- **`adk.Orchestrator`**: The control loop that manages transitions between agents and tool invocation.
- **`adk.web`**: An interactive dashboard for real-time inspection of agent reasoning and tool usage.

## 3. Agent Lifecycle
The ADK enforces a cyclical lifecycle:
1. **Instruction Ingestion**: The agent is initialized with a System Prompt.
2. **Observation**: The agent receives user input or tool output.
3. **Execution**: The agent selects a tool or provides a terminal response.
4. **Validation**: The orchestrator verifies outputs against defined schemas.

## 4. Integration Points for OpenAgent
- **Orchestration**: Replace OpenAgent's monolithic `cli.py` logic with an ADK `Orchestrator`.
- **Intents**: Map OpenAgent "Intents" to ADK Agent goals.
- **Skills**: Migrate `RepoScanner` and `DocReader` into ADK `@tool` sets.
- **Auditing**: Leverage ADK's structured output to validate `AssessmentResult` more reliably than raw regex parsing in `assessor.py`.
