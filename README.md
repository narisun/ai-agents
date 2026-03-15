# Agent Orchestration & Logic (`ai-agents`)

## Overview
This repository contains the core cognitive workflows for our enterprise applications. It defines how agents think, plan, retrieve context, and execute actions using standardized frameworks.

## Core Components
* [cite_start]**Agent Framework (LangGraph):** We use LangGraph as our primary agent framework to define deterministic execution paths and handle state management via the `PostgresSaver` checkpointer[cite: 9, 118].
* [cite_start]**Safety via Bedrock Guardrails:** Instead of complex, self-managed policy engines, we enforce input/output rails and sensitive data filtering natively at the API boundary using Amazon Bedrock Guardrails [cite: 172-173, 183].
* [cite_start]**Prompt Registry:** Version-controlled prompts designed to maximize the LiteLLM cache [cite: 105-113].
* [cite_start]**Continuous Evaluation (RAGAS):** We treat evaluation as a strict CI/CD gate, not a dashboard [cite: 21-22]. [cite_start]Pull requests are blocked if metrics like Faithfulness drop below 0.87 or Answer Relevancy drops below 0.82 [cite: 279-284].

## Design Philosophy
Agent autonomy must be bounded. We consolidated the agent topologies (reasoning, action, critique) into cohesive LangGraph state machines rather than heavily distributed microservices. [cite_start]This eliminates network overhead and simplifies debugging while maintaining strict quality gates for financial data[cite: 281].

## Folder Structure

```
ai-agents/
├── agents/
│   ├── commercial_banking/
│   │   ├── orchestrator.py      # Main LangGraph StateGraph definition
│   │   ├── nodes/               # Reasoning, Retrieval, and Action nodes
│   │   └── state.py             # TypedDict for agent state
├── prompts/
│   ├── system_prompts/          # Versioned Jinja2 system prompts
│   └── few_shot/                # Cached examples for LLM context
├── evals/
│   ├── ragas_ci/                # RAGAS metrics and golden datasets
│   └── red_team/                # Automated adversarial probe scripts
└── README.md
```