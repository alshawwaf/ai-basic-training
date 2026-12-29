# Check Point AI Agent Security

## Overview

AI Agent Security, an early access release, discovers the AI agents that an organisation builds and deploys, rates the risk of each agent's configuration, and protects agent behaviour at runtime. Unlike copilots that assist human analysts, AI agents act independently — they observe their environment, reason about the next step, execute actions through tools, and evaluate results. This autonomy introduces a new class of security risks: agents with excessive permissions, unmonitored data flows, and tool access that bypasses traditional security controls.

## The Agent Loop

Autonomous AI agents operate in a continuous cycle:

1. **Observe** — ingest data from the environment (logs, APIs, databases)
2. **Reason** — use an LLM or decision model to determine the next action
3. **Act** — invoke tools via protocols such as MCP (Model Context Protocol) to execute the chosen action
4. **Evaluate** — assess the result and decide whether to continue, retry, or escalate

Each phase of this loop introduces potential security risks that AI Agent Security is designed to monitor and control.

## Key Capabilities

| Capability | Description |
|-----------|-------------|
| Agent Inventory | Discovers agents on connected platforms (Amazon Bedrock and AgentCore, Google Cloud, Microsoft Copilot Studio, Salesforce Agentforce, n8n, Relevance AI) and records their owner, model, tools, and MCP servers |
| Invocation Monitoring | AI Guardrails, the runtime layer, screens the prompts, tool calls, tool responses, and outputs that the application sends to the Guard API |
| Risk Assessment | Rates each agent Critical, High, Medium, or Low from its configuration, including tools that can carry sensitive data outward and toxic combinations of capabilities |
| Behavioural Analysis | The Dangerous Deviation detector (beta) judges each tool call against the conversation and flags data leakage, privilege escalation, or destruction that nothing in the user or system messages asked for |
| Least-Privilege Enforcement | The Tool Allow/Deny List controls which tools an agent may call at runtime; the risk assessment reports agents with more tools or permissions than their task needs |

## Threat Landscape

- **Excessive permissions:** Agents granted broad tool access can take unintended destructive actions
- **Data exfiltration via tools:** A compromised agent can use legitimate tool calls to extract sensitive data
- **Prompt injection via tool responses:** Malicious content in tool output can manipulate the agent's reasoning step
- **Shadow agents:** Unsanctioned agents deployed by developers or business units without security oversight
