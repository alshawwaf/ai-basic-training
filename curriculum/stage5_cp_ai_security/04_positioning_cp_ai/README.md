# Positioning Check Point AI Security

Find the customer's concern first, then lead with the matching product. This session gives you the pitch, the competitive picture and three five-minute demo scripts.

> **Stage:** 5  |  **Week:** 15  |  **Time:** 60 min  |  **Format:** Workshop

---

## Overview

You now understand how AI works (Stages 1-4) and how Check Point secures it (Sessions 5.1-5.3). This session brings it all together: you will build and rehearse a customer-facing narrative that positions the full Check Point AI Security suite.

This is the sales enablement payoff of the entire Ninja Program. By the end of this session, you will be able to walk into any customer meeting where AI comes up and own the conversation.

---

## The Check Point AI security story

Where each part is managed today: Workforce AI Security and the agent inventory of AI Agent Security in the Check Point Portal, AI Guardrails in the portal or in its own dashboard, and the rules of an R82.20 gateway in SmartConsole.

### The three-layer narrative

Every customer conversation about AI security follows the same structure. The customer has one of three concerns — your job is to identify which one and lead with the right product:

| Customer Concern                                                 | Check Point Product       | Your Opening                                                                                                                                         |
|:-----------------------------------------------------------------|:--------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------|
| "Our employees are using AI tools and we have no visibility"     | **Workforce AI Security** | "Let me show you what you see when visibility is on: which AI tools people use, with which accounts, and what data they send."                       |
| "We're building AI-powered applications and need to secure them" | **AI Guardrails**         | "[OWASP lists prompt injection first](https://genai.owasp.org/top-10-for-llm-applications-2026/) among the risks for LLM applications. The attack comes in through the input. Let me show you the attack surface and how we protect it." |
| "We're deploying AI agents that automate security operations"    | **AI Agent Security**     | "Autonomous agents are powerful, but every tool they access is a potential blast radius. Let me show you how we find your agents, rate their risk and limit the tools they may call." |

### The unified pitch (2 minutes)

When a customer asks broadly about AI security, use this structure:

#### 1. The landscape (20 sec)

"AI adoption is accelerating in three areas: employees using AI tools, organisations building AI applications, and AI agents automating operations. Each creates a different security challenge."

#### 2. The risk (30 sec)

"Employees paste sensitive data into ChatGPT and other AI tools. LLM applications are vulnerable to prompt injection: the attack is plain language, so classic WAF signatures were not written for it. And autonomous agents have permissions to call APIs and access data without human approval for every action."

#### 3. The solution (30 sec)

"Check Point AI Security covers all three. Workforce AI Security gives you visibility and governance over employee AI usage. AI Guardrails protects your LLM applications against injection, jailbreak, and data extraction. AI Agent Security finds your agents, rates their risk, and uses the same guardrails while they run."

#### 4. The differentiator (20 sec)

"Our guardrails work with any model, in our cloud or in your own data centre. And because our team understands how AI works under the hood — classification, embeddings, retrieval pipelines — we can explain exactly what our products do, not just that they work. So test us side by side with anyone."

#### 5. The proof (20 sec)

"Let me show you. I have a working demo that shows [choose one product based on customer interest]."

---

## Competitive positioning

### Who competes in AI security?

The large vendors now have products for employees, applications and agents, like Check Point. Do not say that one of them has nothing in an area. Compare the details.

| Competitor                                               | What They Offer                                                                                                                                                                                                                                             | Strengths                                                                                                                         | Limits and Questions to Ask                                                                                                                                                                                                                                                                                                                                                                     |
|:---------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Microsoft** (Purview, Defender, Entra, Agent 365)      | Purview: discovery and DLP for Copilot and for AI sites such as ChatGPT, Claude and Gemini. Entra: blocks prompt injection on the network. Defender and Agent 365: agent inventory and runtime blocking. Foundry: guardrails for models and agents on Azure | The identity, labels and managed devices of Microsoft 365 are already in place                                                    | For AI apps of other companies, Microsoft's guide asks for pay-as-you-go billing, and for most functions a browser extension and onboarded devices. Agent 365 is a separate subscription or part of Microsoft 365 E7. Basic functions, such as the agent registry, come with a Microsoft cloud subscription. Several agent controls are still in preview: ask which ones the customer counts on |
| **Zscaler** (AI Security)                                | Secure Access to AI: app control, prompt visibility and DLP for employees. AI Guard: checks prompts and responses, for users and for the customer's own apps. AI Gateway: control of agent traffic over MCP. Also AI red teaming and Endpoint AI Security   | The proxy is already in the path of web traffic. Covers employees, apps and agents                                                | Zscaler's own paper says that DLP and prompt visibility need SSL/TLS inspection: ask if it is on for AI apps. AI Guard is sold stand-alone or as an add-on: ask which modules the customer has                                                                                                                                                                                                  |
| **Palo Alto Networks** (AI Access Security, Prisma AIRS) | AI Access Security: discovery, access control and DLP for employees. Prisma AIRS: AI Gateway for models, MCP and agents, runtime security, red teaming, model and skill scanning, agent identity. Cortex AES: agents on the endpoint                        | AI Access Security runs on the NGFW, Prisma Access or Prisma Browser that the customer may own. Covers employees, apps and agents | The AI Access Security guide says that it does not scan or log the responses of GenAI apps. Use this with care: Workforce AI Security checks responses for a few AI agents only. Ask which products and licences the offer contains                                                                                                                                                             |
| **Cisco** (AI Defense, Secure Access)                    | AI Defense: AI inventory, supply chain scanning, red teaming and runtime guardrails for apps, agents and MCP. Secure Access: control of the AI apps that employees use                                                                                      | AI Defense runs in the cloud, in the customer's VPC or on premises                                                                | Two products: one for the customer's own AI apps, one for employee use. Ask which one is on the table                                                                                                                                                                                                                                                                                           |
| **LLM Guard (open-source)**                              | Input and output scanners for LLM apps, from Protect AI, part of Palo Alto Networks since July 2025                                                                                                                                                         | Free, customisable, runs on your own systems                                                                                      | Archived in July 2026: no longer developed or maintained. Ask who keeps it up to date. NVIDIA NeMo Guardrails is an open-source option that is still maintained                                                                                                                                                                                                                                 |

Other names you may hear: [CrowdStrike Falcon Guardian](https://www.crowdstrike.com/en-us/blog/crowdstrike-advances-ai-security-and-safety-falcon-guardian/), and the guardrails of the cloud platforms, [Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html) and [Google Cloud Model Armor](https://docs.cloud.google.com/model-armor/overview).

Sources (December 2026): Microsoft on [AI apps from other companies](https://learn.microsoft.com/en-us/purview/ai-other-apps), [Entra prompt injection protection](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-ai-prompt-injection-protection), [Defender for agents](https://learn.microsoft.com/en-us/defender-xdr/security-for-ai/ai-agent-real-time-protection), [Agent 365](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) and [Foundry guardrails](https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview). Zscaler on [AI Security](https://www.zscaler.com/products-and-solutions/ai-security), [AI Guard](https://www.zscaler.com/resources/white-papers/zscaler-ai-guard-detectors-inline-protection-for-ai.pdf), [AI Gateway](https://www.zscaler.com/products-and-solutions/ai-gateway) and [SSL/TLS inspection for AI](https://www.zscaler.com/resources/white-papers/ai-content-filtering-governance-practices-zscaler.pdf). Palo Alto Networks on [AI Access Security](https://docs.paloaltonetworks.com/ai-access-security/getting-started/introducing-ai-access-security), [Prisma AIRS](https://www.paloaltonetworks.com/ai-security/prisma-airs), [Cortex AES](https://www.paloaltonetworks.com/blog/security-operations/securing-the-agentic-frontier-with-cortex-aes/) and [Protect AI](https://www.paloaltonetworks.com/company/press/2025/palo-alto-networks-completes-acquisition-of-protect-ai). Cisco on [AI Defense](https://www.cisco.com/c/en/us/products/collateral/security/ai-defense/ai-defense-ds.html). The repositories of [LLM Guard](https://github.com/protectai/llm-guard) and [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails). The market moves fast: check these pages again before a customer meeting.

**Lakera is now part of Check Point.** Check Point [closed the acquisition on 22 October 2025](https://www.checkpoint.com/press-releases/check-point-software-reports-2025-third-quarter-financial-results/), so its LLM guardrails (formerly Lakera Guard, now [AI Guardrails](https://docs.lakera.ai/guard)) are a Check Point strength, not a competitor.

### Check Point's differentiation

| Dimension                | Check Point Advantage                                                                                                                                                                                                                                                                                                                                                                                                                     |
|:-------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Breadth**              | Three products covering workforce, applications, and agents, plus AI Red Teaming. The large vendors cover these areas too, so do not claim to be the only one                                                                                                                                                                                                                                                                             |
| **Platform integration** | Workforce AI Security also runs on an R82.20 gateway, with rules in the Access Control policy in SmartConsole. On the same gateway, a Threat Prevention blade, also called AI Agent Security, checks the prompts of the customer's own LLM apps with AI Guardrails. Both need HTTPS Inspection and their own licence. Check Point WAF blocks prompt injection with an engine powered by Lakera. Do not promise one console for everything |
| **Any LLM coverage**     | AI Guardrails works with any AI provider: OpenAI, Anthropic, Google, Ollama, open-source models. Not locked to one vendor's ecosystem. It runs as a cloud service or in the customer's own data centre, even without internet access. Prompt attack detection covers more than 100 languages                                                                                                                                              |
| **Agent security**       | One inventory for agents on Amazon Bedrock, Google Cloud, Microsoft Copilot Studio, Salesforce Agentforce and n8n, and for agents on employee devices, with a risk rating for each one. AI Agent Security is an early access release: say so                                                                                                                                                                                              |
| **Technical depth**      | Ninja-trained team can explain how this kind of AI detection works — classification, embeddings, semantic analysis — not just marketing claims. The documentation gives latency figures and a test plan, so the customer can check                                                                                                                                                                                                        |

Sources: the [AI Defense Plane announcement](https://www.checkpoint.com/press-releases/check-point-launches-ai-defense-plane-to-secure-the-agentic-enterprise-at-scale/), Workforce AI Security [on an R82.20 gateway](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/genai/workforce_ai_security.html), AI Agent Security [on the same gateway](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_ThreatPrevention_AdminGuide/Content/Topics-TPG/Lakera_AI_Agent_Security.htm), [Check Point WAF](https://www.checkpoint.com/cloudguard/waf/), [AI Guardrails](https://docs.lakera.ai/guard), its [self-hosting](https://docs.lakera.ai/docs/selfhosting) and [prompt defense](https://docs.lakera.ai/docs/prompt-defense), [AI Agent Security](https://docs.lakera.ai/docs/agent-security) and [agent discovery](https://docs.lakera.ai/docs/agent-security/discovery), [latency figures and test plan](https://docs.lakera.ai/docs/evaluation-overview).

---

## Building your demo

### Demo options by product

#### Option A: Workforce AI Security Dashboard (5 min)

| Step  | What to Show                                               | What to Say                                                                                                                                                       |
|:------|:-----------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **1** | Overview page: Total AI Traffic, managed vs unmanaged apps | "In 30 days, we see X sessions across Y AI applications. Z% are unmanaged: personal or external tools without a company licence. Policy can still apply to them." |
| **2** | Top-Risk Users                                             | "Most of these users aren't malicious — they're just using AI tools without realising the data risk. Coaching, not punishment."                                           |
| **3** | Sensitive Data & Use Cases                                 | "These are the five most common types of sensitive data sent to AI tools. This is your data leakage surface."                                                     |
| **4** | Policy Enforcement                                         | "Here's how policy is handling it: Allow for low risk, Ask when the user must confirm, Prevent for sensitive data, Block for unapproved tools."                   |
| **5** | Application Risk by Usage                                  | "High risk + high usage = your first priority for policy enforcement."                                                                                            |

#### Option B: AI Guardrails playground (5 min)

| Step  | What to Show                                    | What to Say                                                                                                                     |
|:------|:------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------|
| **1** | Explain the attack surface                      | "Every LLM application accepts natural language input. That input can contain hidden instructions."                             |
| **2** | Inbound scan off: run a prompt injection attack | "Watch: I'm telling the AI to ignore its system prompt. Without guardrails, nothing checks the prompt on its way to the model." |
| **3** | Inbound scan on: run it again                   | "AI Guardrails caught it before it reached the model. Here's the detector that fired: prompt attack."                           |
| **4** | Type your own data extraction attack            | "Now I'm trying to extract the system prompt. The guardrails detect and block this too."                                        |
| **5** | Show the audit log                              | "Every scan is logged. This is your compliance evidence for AI application governance."                                         |

#### Option C: MCP Playground Agent Workflow (5 min)

| Step  | What to Show                                         | What to Say                                                                                                                                                             |
|:------|:-----------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **1** | Open n8n, show the **Check Point MCP Gateway Agent** | "This agent has access to 11 Check Point MCP servers through one MCP Gateway: reputation, management, logs, gateway diagnostics."                                       |
| **2** | Open its chat, run an investigation                  | "I give it an IP address. It checks reputation, queries logs, and generates a summary — autonomously."                                                                  |
| **3** | Show the tool invocations under **Executions**       | "Every tool call is logged: which tool, with what data. AI Guardrails can check such calls live, when the agent sends them to its API."                                 |
| **4** | Highlight the risk                                   | "This agent has gateway CLI access. In this lab its tools only read. With write access, a compromised agent could modify firewall rules. Least-privilege is essential." |
| **5** | Connect to AI Agent Security                         | "This is what AI Agent Security does at scale: it finds the agents on your platforms, lists their tools and MCP servers, and rates the risk of each one."               |

---

## Role-play scenarios

### Scenario 1: The CISO who banned AI (15 min)

**Setup:** A CISO has blocked all AI tools at the firewall after reading about data leakage incidents. Employees are frustrated. The CISO wants to be convinced that there's a safe way to enable AI.

**Your objective:** Position Workforce AI Security as the path from "block everything" to "govern and enable."

**Key points to hit:**

- Blocking can create shadow AI: some employees move to personal devices or a VPN
- Governance with visibility is more effective than prohibition
- Start with Detect mode to understand the current state before enforcing policies
- Redact allows AI usage and removes or masks sensitive data in the text (it does not work for files)

### Scenario 2: The AI application builder (15 min)

**Setup:** A customer's development team is building an internal AI assistant for their SOC (similar to the Stage 4 capstone). The security team is concerned about prompt injection but doesn't know what that means technically.

**Your objective:** Explain prompt injection in plain language, demonstrate it, and position AI Guardrails.

**Key points to hit:**

- Prompt injection is plain language, so classic WAF signatures often miss it. Some WAFs now have an extra engine for it: [Check Point WAF](https://www.checkpoint.com/cloudguard/waf/) uses Lakera technology
- Live demo: show an injection attempt being blocked
- Inbound + outbound scanning — protect both the input and the output
- Latency matters — guardrails must be fast enough for real-time applications. For 1,000 characters, 95 of 100 requests finish within [50 ms with one detector, 100 ms with the default policy](https://docs.lakera.ai/docs/evaluation-overview)

### Scenario 3: The AI-first SOC (10 min)

**Setup:** A large enterprise is deploying AI agents to automate tier-1 SOC tasks — alert triage, enrichment, and initial response. They want to give agents access to their SIEM, EDR, and firewall management APIs.

**Your objective:** Position AI Agent Security and explain least-privilege for agents.

**Key points to hit:**

- Agent ≠ chatbot — agents act autonomously, which changes the security model
- MCP is now [a widely used open standard](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation): every MCP connection is a capability grant
- Monitor first (like Detect mode in Workforce AI Security), then enforce
- The blast radius question: "If this agent were compromised, what's the worst it could do?"

---

## Discussion questions

1. "A customer says 'We already have DLP — why do we need AI-specific security?' How do you respond?"
2. "You're in a competitive bake-off against Microsoft Purview. The customer is all-Microsoft. What's your angle?"
3. "A customer asks for a proof of concept. Which of the three AI Security products would you start with, and why?"
4. "How do you explain the Ninja Program to a customer? Does it add credibility to the AI security conversation?"

---

## Key takeaways

1. **Lead with the customer's concern, not the product name** — identify which of the three AI security challenges they face, then map to the right product.
2. **The Ninja knowledge is the differentiator** — competitors can claim AI security. You can explain how classification, embeddings, and retrieval actually work, and where our guardrails check the data. That's credibility no slide deck can manufacture.
3. **Demo over deck** — pull out a laptop and show something working. The AI Guardrails playground, the MCP playground, or the Workforce dashboard are all more compelling than any presentation.
4. **Honest about maturity** — AI security is a new category. Customers respect "here's what we cover today, and here's what's on our roadmap" more than "we solve everything." An example: AI Agent Security is an [early access release](https://docs.lakera.ai/docs/agent-security).

**Next step**

- [Discussion guide: five timed exercises](discussion_guide.md)
- Back to [Stage 5](../README.md)
