# Stage 6: CP AI Security

Stages 1 to 5 showed how AI works, from the first model to the AI factory. This last stage turns that knowledge into customer conversations. You learn what Check Point's AI security products do, try them, and practise presenting them.

## What you can do afterwards

- Show a customer how to find and govern the AI tools that employees use.
- Test an application against prompt injection and jailbreaks.
- Explain what can go wrong when an AI agent has tools, and how to limit it.
- Say how an AI application is tested and attacked on purpose before it goes live.
- Explain what AI changes for attackers, and what it can take over in a SOC.
- Tell a law from a standard and a framework, and say what a customer can show an auditor.
- Choose the right product for a concern, and name its limits yourself.

## The products

Check Point calls its AI security as a whole the **AI Defense Plane** ([checkpoint.com](https://www.checkpoint.com/ai-security/)). This stage covers three products:

| Product | What it protects |
|:--|:--|
| **Workforce AI Security** | Company data, when employees use tools such as ChatGPT, Copilot or Cursor |
| **AI Guardrails** | Applications built on a language model: it checks what goes in and what comes out |
| **AI Agent Security** | Agents and their tools: it finds them, rates their risk and controls their actions |

AI Guardrails is also the runtime layer of AI Agent Security. Two more names come up. **AI Red Teaming** attacks a customer's AI to find its weaknesses ([documentation](https://docs.lakera.ai/red)). It was in limited release at its launch in March 2026, and the lesson Testing and Red Teaming AI covers it. **AI Network Firewall** stands for the AI checks on an R82.20 gateway ([release notes](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_RN/Content/Topics-RN/Introduction.htm)).

> **Warning:** In December 2026 the [documentation](https://docs.lakera.ai/docs/agent-security) still called AI Agent Security an early access release. Check its status before you promise a feature.

## The seven lessons

8 hours 30 minutes together. Guardrails come before agents, because the agent lesson uses them.

| Lesson | What you do | Time |
|:--|:--|:--|
| 6.1 [Workforce AI Security](01_workforce_ai_security/README.md) | Build a policy and read a dashboard | 60 min |
| 6.2 [AI Guardrails](03_ai_guardrails/README.md) | Attack a protected model in a lab, then place guardrails among the ten OWASP risks | 90 min |
| 6.3 [AI Agent Security + MCP](02_ai_agent_security/README.md) | Build an agent with two tools, guard it and limit what it may do | 120 min |
| 6.4 [Testing and Red Teaming AI](05_ai_red_teaming/README.md) | Measure a failure rate, build an evaluation and plan a red team | 75 min |
| 6.5 [Attackers and Defenders with AI](06_attackers_and_defenders/README.md) | Decide which checks still stop a faked call, and what an assistant saves a SOC | 45 min |
| 6.6 [AI Governance and Law](07_ai_governance/README.md) | Sort the rules, classify AI uses and build an inventory | 60 min |
| 6.7 [Positioning Check Point AI Security](04_positioning_cp_ai/README.md) | Rehearse a pitch, a demo and four role-plays | 60 min |

## What it builds on

- **Classification (stage 1):** recognising sensitive data, and the price of false alarms.
- **Embeddings and RAG (stage 4):** what customers build, and why attacks hide in documents.
- **Tool calling and agents (stage 4):** you built what the agent lesson now secures.
- **AI factories (stage 5):** the fourth customer concern in the last lesson.

## Before you start

- **Lesson 6.2:** Python 3.10 to 3.12 or Docker, an AI Guardrails account, and the [playground](https://github.com/alshawwaf/ai-guardrails-demo).
- **Lesson 6.3:** Docker with at least 4 CPUs and 8 GB of memory (16 GB without a cloud model key), and the [agent playground](https://github.com/alshawwaf/cp-agentic-mcp-playground). That repository is private, so ask the program lead for access.
- **Demos:** a demo tenant in the Check Point Portal, also from the program lead.

## The end of the course

The stage has no coding project. Its final task is the demo that you build and present in the last lesson, Positioning Check Point AI Security.

- **Start:** [Workforce AI Security](01_workforce_ai_security/README.md)
- **Previous stage:** [Stage 5: AI Factories](../stage6_ai_factories/README.md)
