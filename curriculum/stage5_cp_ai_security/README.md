# Stage 5 — Check Point AI Security

Stages 1 to 4 taught you how AI works from the ground up. This stage connects that knowledge to the products you sell and the problems your customers face. By the end you can explain how the suite works, demo it with technical depth and position it with confidence.

Four sessions, 5 hours together.

---

## The Check Point AI Security Suite

Check Point calls its AI security as a whole the **AI Defense Plane**. The products in it are Workforce AI Security, AI Agent Security and AI Red Teaming ([checkpoint.com](https://www.checkpoint.com/ai-security/), [docs.lakera.ai](https://docs.lakera.ai/introduction)). You will also hear **AI Network Firewall**. That is the name for the AI checks on an R82.20 gateway ([release notes](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_RN/Content/Topics-RN/Introduction.htm)), and Sessions 5.1 to 5.3 say what they cover.

This stage covers the first two and gives AI Guardrails its own session. AI Guardrails is the runtime layer of AI Agent Security, and customers can also buy it alone. AI Red Teaming, where experts or an automated tool attack models, applications and agents to find weaknesses, is not part of this stage ([overview](https://docs.lakera.ai/introduction), [documentation](https://docs.lakera.ai/red)).

| Product                   | What It Does                                                                                                                                                                                       | Under the Hood                                                                                                                                                                                                                  |
|:--------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Workforce AI Security** | Finds and governs the AI tools employees use (ChatGPT, Claude, Copilot, Cursor). Enforces policy: allow, ask, redact, detect, prevent, block. Protects sensitive data from leaking to AI services. | Browser extension, desktop client or R82.20 gateway. Pattern rules and AI classification for sensitive data, policy engine with real-time inline scanning                                                                       |
| **AI Agent Security**     | Secures the AI agents an organisation builds and deploys. Finds the agents, their tools and MCP servers, rates the risk of each agent, and controls their actions at runtime.                      | Connections to cloud and agent platforms for discovery, risk findings mapped to OWASP and MITRE ATLAS, AI Guardrails as the runtime layer                                                                                       |
| **AI Guardrails**         | Defends LLM applications and agents against prompt injection, jailbreaks, data leakage, malicious links and harmful content.                                                                       | An API that screens input and output with machine learning, language models and rules. It flags a threat, and the application decides what to do. An R82.20 gateway can make the call instead and block prompt injection itself |

The documentation calls AI Agent Security an early access release whose coverage is still growing. Check its status before you promise a feature to a customer ([evaluation guide](https://docs.lakera.ai/docs/agent-security-evaluation)).

---

## Why this stage matters

Many concepts from the program map to something in these products:

| Program Concept                   | Where It Appears in Check Point AI Security                                                                                           |
|:----------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------|
| **Classification (Stage 1)**      | Sensitive data detection in Workforce AI Security — classifying content as PII, credentials, source code, etc.                        |
| **Feature engineering (Stage 2)** | The fields of each event in Workforce AI Security: application, managed or unmanaged account, user action, sensitive data, risk level |
| **Anomaly detection (Stage 2)**   | Closest match: the Dangerous Deviation detector flags dangerous tool calls that neither the user nor the system prompt asked for      |
| **Neural networks (Stage 3)**     | NLP models powering content analysis, prompt classification, and semantic understanding                                               |
| **Embeddings (Stage 4)**          | Comparing meaning instead of exact words: a semantic custom guardrail also catches paraphrases                                        |
| **RAG (Stage 4)**                 | Understanding what customers are building — and what AI Guardrails protects                                                           |
| **LLM security (Stage 4)**        | The entire AI Guardrails product — defending the systems you learned to build                                                         |

---

## Sessions

| #       | Session                                                               | Format                | Time   | Hands-On                                                 |
|:--------|:----------------------------------------------------------------------|:----------------------|:-------|:---------------------------------------------------------|
| **5.1** | [Workforce AI Security](01_workforce_ai_security/README.md)           | Lecture + walkthrough | 60 min | Dashboard exploration, policy creation exercise          |
| **5.2** | [AI Agent Security + MCP](02_ai_agent_security/README.md)             | Lecture + lab         | 90 min | cp-agentic-mcp-playground — build a Check Point workflow |
| **5.3** | [AI Guardrails](03_ai_guardrails/README.md)                           | Lecture + lab         | 90 min | AI Guardrails playground: test attack prompts, compare defenses |
| **5.4** | [Positioning Check Point AI Security](04_positioning_cp_ai/README.md) | Workshop              | 60 min | Build and rehearse a customer-facing demo                |

### All pages of this stage

| Session                       | Page                                                                                                             | Discussion guide                                                                                                                 |
|:------------------------------|:-----------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------|
| 5.1 Workforce AI Security     | [Session page](01_workforce_ai_security/README.md): what it does, where it runs, the six policy actions, dashboard walkthrough | [Five exercises](01_workforce_ai_security/discussion_guide.md): shadow AI audit, policy matrix, debate, customer scenario        |
| 5.2 AI Agent Security and MCP | [Session page](02_ai_agent_security/README.md): agents, MCP, what the product monitors, playground lab          | [Five exercises](02_ai_agent_security/discussion_guide.md): agent risk assessment, MCP mapping, attack the agent, customer pitch |
| 5.3 AI Guardrails             | [Session page](03_ai_guardrails/README.md): LLM attack types, scanning pipeline, AI Guardrails playground lab                | [Five exercises](03_ai_guardrails/discussion_guide.md): attack design, false positive tuning, architecture whiteboard            |
| 5.4 Positioning the suite     | [Session page](04_positioning_cp_ai/README.md): the pitch, competitors, demo scripts, role-play                 | [Five exercises](04_positioning_cp_ai/discussion_guide.md): elevator pitch, competitive bake-off, objection gauntlet             |

---

## Prerequisites

- Stages 1 to 4 completed (or concurrent with Stage 4)
- Docker on macOS or Linux for Session 5.2, with at least 4 CPUs and 8 GB of memory, or 16 GB without a cloud model key (optional for Session 5.3, which also runs with Python)
- Access to a Check Point Portal (formerly Infinity Portal) demo tenant (provided by program lead)
- GitHub access to clone the lab repos. The repository for Session 5.2 is private, so ask the program lead for access

### Lab repositories

| Repo                                                                                | Used In     | Purpose                                                                                                         |
|:------------------------------------------------------------------------------------|:------------|:----------------------------------------------------------------------------------------------------------------|
| [cp-agentic-mcp-playground](https://github.com/alshawwaf/cp-agentic-mcp-playground) | Session 5.2 | Docker-based AI sandbox with 14 Check Point MCP servers, an MCP Gateway, n8n, Flowise, Langfuse, Ollama, Qdrant |
| [ai-guardrails-demo](https://github.com/alshawwaf/ai-guardrails-demo)               | Session 5.3 | LLM security testing platform with 25 attack prompts and a benchmark against other guardrails                   |

---

## What you will be able to do after Stage 5

- Explain how Workforce AI Security monitors and governs AI tool usage — and why organisations need it
- Demonstrate how AI Agent Security secures MCP-based agentic workflows
- Test LLM applications against prompt injection and jailbreak attacks using AI Guardrails
- Position the full Check Point AI Security suite against competitors with technical specificity
- Deliver a customer-facing demo that connects AI fundamentals to Check Point's implementation

**Start here**

- [Session 5.1: Workforce AI Security](01_workforce_ai_security/README.md)
- Background: [Stage 4: Generative AI](../stage4_genai/README.md)
