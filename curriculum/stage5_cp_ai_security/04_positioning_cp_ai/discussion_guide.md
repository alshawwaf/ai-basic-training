# Discussion Guide — Session 5.4: Positioning Check Point AI Security

> **For facilitators and self-study.** Read the [session text](README.md) first. Then use these exercises during the live session, or work through them on your own.
>
> The session has 60 minutes. Let people do exercise 3 (demo selection) beforehand. The other four then fill the hour exactly, so keep to the times.

---

## Exercise 1: Elevator pitch practice (15 min)

### Task, Round 1: Deliver (6 min)

Each participant delivers the 2-minute unified Check Point AI Security pitch to a partner. The pitch should cover:

- The problem (shadow AI, unprotected LLM applications, ungoverned agents)
- The solution (Workforce AI Security + AI Guardrails + AI Agent Security)
- The differentiator (guardrails for any model, cloud or self-hosted, enforcement on devices and on R82.20 gateways, a team that can explain the detection)
- The call to action

**Partner feedback form:**

| Criterion                                        | Score (1-5) | Notes |
|:-------------------------------------------------|:------------|:------|
| Clear problem statement in the first 15 seconds  |             |       |
| All three products mentioned with distinct value |             |       |
| Customer-centric language (not feature-listing)  |             |       |
| Confident delivery, natural pacing               |             |       |
| Compelling close / call to action                |             |       |

### Task, Round 2: Switch (6 min)

Switch roles. The listener now delivers. The new listener scores.

### Task, Round 3: Best pitch (3 min)

Each pair nominates their stronger pitch. The nominees deliver to the full group. Group votes on the most compelling.

**Discussion:**

- What made the winning pitch effective?
- Where did people struggle most — the opening, the middle, or the close?
- How would you adapt this pitch for a 30-second version? What would you cut?

---

## Exercise 2: Competitive bake-off role-play (20 min)

### Setup

Work in pairs. One person plays the **customer**, the other plays the **Check Point SE**.

### Customer context

The customer is evaluating:

- **Microsoft Purview** for AI data governance (they already have Microsoft 365 E5)
- **Zscaler** for AI/ML traffic inspection (already deployed as their SWG)

The customer's perspective:

- "We already pay for Purview — why would we buy another tool?"
- "Zscaler sees all our web traffic, including AI tools. Isn't that enough?"
- "We want to consolidate vendors, not add more."

### Competitive positioning reference

| Capability                 | Microsoft (Purview, Defender, Entra, Agent 365)                                                               | Zscaler                                                                                                       | Check Point AI Security                                                                                                                                                                                                                 |
|:---------------------------|:--------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Shadow AI discovery        | Copilot and AI sites of other companies, such as ChatGPT, Claude and Gemini. Agents in the Agent 365 registry | AI apps, models, agents and MCP servers                                                                       | AI apps in the browser, on the desktop and in developer tools, managed or unmanaged. Agents and MCP servers on devices                                                                                                                  |
| Content inspection depth   | DLP on text and files that users paste or upload to AI sites. Prompts and responses in the audit log          | Prompts, uploads and responses, when SSL/TLS inspection is on                                                 | Workforce AI Security: prompts, text pasted in the browser, files uploaded in the browser or in the ChatGPT and Claude desktop apps. Responses of a few AI agents only. AI Guardrails: prompts and responses of the customer's own apps |
| AI-specific policy actions | Audit / Warn (the user can override) / Block                                                                  | Allow / Caution / Block / Isolate. AI Guard: also Detect, Redact and Coach                                    | Allow / Ask / Detect / Redact / Prevent / Block. Redact does not work for files                                                                                                                                                         |
| Agent security             | Agent 365 as control plane. Defender blocks risky agent actions, partly in preview                            | AI Gateway for MCP and agent-to-agent traffic. Endpoint AI Security                                           | MCP rules per server and tool, a Kill Switch for agent sessions, an agent inventory with risk ratings. AI Agent Security is early access                                                                                                |
| LLM guardrails             | Prompt Shields API. Foundry guardrails for models and agents on Azure                                         | AI Guard for Apps                                                                                             | AI Guardrails: inbound and outbound, any model, cloud service or self-hosted                                                                                                                                                            |
| Deployment for AI tools    | Browser extension and onboarded devices, with pay-as-you-go billing for AI sites of other companies           | Traffic through the Zscaler cloud, with SSL/TLS inspection. Endpoint AI Security uses the same Zscaler client | Browser extension and endpoint client, or an R82.20 gateway with HTTPS Inspection. AI Guardrails: an API call from the app, or an R82.20 gateway for apps that use a cloud model                                                        |

Sources (December 2026): Microsoft on [AI apps from other companies](https://learn.microsoft.com/en-us/purview/ai-other-apps), [Defender for agents](https://learn.microsoft.com/en-us/defender-xdr/security-for-ai/ai-agent-real-time-protection), [Agent 365](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365), [Prompt Shields](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection) and [Foundry guardrails](https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview). Zscaler on [AI Security](https://www.zscaler.com/products-and-solutions/ai-security), [AI Guard](https://www.zscaler.com/resources/white-papers/zscaler-ai-guard-detectors-inline-protection-for-ai.pdf), [AI Guard for Apps](https://www.zscaler.com/products-and-solutions/ai-guard-for-apps), [AI Gateway](https://www.zscaler.com/products-and-solutions/ai-gateway), [Endpoint AI Security](https://www.zscaler.com/blogs/product-insights/new-innovations-securing-ai-agents-everywhere) and [SSL/TLS inspection for AI](https://www.zscaler.com/resources/white-papers/ai-content-filtering-governance-practices-zscaler.pdf). Check Point on [Workforce AI Security](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf), R82.20 gateways for [employees](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/genai/workforce_ai_security.html) and for [own apps](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_ThreatPrevention_AdminGuide/Content/Topics-TPG/Lakera_AI_Agent_Security.htm), [AI Guardrails](https://docs.lakera.ai/guard) and [AI Agent Security](https://docs.lakera.ai/docs/agent-security). The market moves fast: check these pages again before a customer meeting.

### Round 1 (10 min)

The Check Point SE positions against the competitive landscape. The customer pushes back using the objections above.

### Round 2 (10 min)

Switch roles.

### Debrief

- What arguments worked best against the "we already have Purview" objection? A good answer accepts that Purview also covers ChatGPT, Claude and Gemini. Then it asks about the pay-as-you-go billing for these apps, the devices that are not onboarded, and the AI apps that the customer builds.
- What arguments worked best against the "Zscaler already sees AI traffic" objection? A good answer accepts that Zscaler reads prompts when SSL/TLS inspection is on. Then it asks which AI modules they have, and if the prompts of their own apps may leave their data centre: AI Guardrails can run there.
- When the customer said "consolidate vendors, not add more," what was the most effective counter? If they have Check Point gateways, start there: with a Workforce AI Security licence, an R82.20 gateway can enforce the AI rules.
- Where did you feel weakest in your positioning? What do you need to learn more about?

---

## Exercise 3: Demo selection (10 min)

### Customer profiles

**Customer 1: CISO worried about data leakage**

- Industry: Financial services
- Pain: Board has asked for a report on AI risk exposure
- Current state: No AI policy, no visibility, employees using 10+ AI tools
- Technical maturity: Low (no SIEM, basic firewall, outsourced SOC)

**Customer 2: DevSecOps team building a chatbot**

- Industry: Technology / SaaS
- Pain: Shipping a customer-facing LLM application, concerned about prompt injection and data poisoning
- Current state: Application in staging, using an OpenAI model via API, no guardrails
- Technical maturity: High (mature CI/CD, Kubernetes, existing security tooling)

**Customer 3: SOC team automating with agents**

- Industry: Large enterprise (10,000+ employees)
- Pain: 15,000 alerts/day, 60% false positives, struggling to hire analysts
- Current state: Evaluating AI agents for triage, enrichment, and response
- Technical maturity: High (Splunk, CrowdStrike, Palo Alto, mature SOC)

### Task

For each customer, choose the demo option that would have the most impact and explain your reasoning:

| Demo Option  | Focus                                                                      | Best For |
|:-------------|:---------------------------------------------------------------------------|:---------|
| **Option A** | Workforce AI Security: shadow AI discovery, policy enforcement, dashboard  |          |
| **Option B** | AI Guardrails: prompt injection detection, content filtering, architecture |          |
| **Option C** | AI Agent Security + MCP: agent governance, least privilege, audit trail    |          |

| Customer               | Your Demo Choice | Why This Demo? | Opening Statement to Customer |
|:-----------------------|:-----------------|:---------------|:------------------------------|
| 1: CISO / data leakage |                  |                |                               |
| 2: DevSecOps / chatbot |                  |                |                               |
| 3: SOC / agents        |                  |                |                               |

**Discussion:**

- Did everyone agree on the demo choice for each customer? Where did opinions differ?
- Would you ever show more than one demo in a single meeting? When is that appropriate vs. when does it dilute the message?
- How would you handle a customer who says "Show me everything"?

---

## Exercise 4: Objection gauntlet (15 min)

One volunteer sits in the "hot seat." The rest of the group fires AI security objections one at a time. The volunteer must handle each objection using the **ACE** (Acknowledge, Challenge, Explore) and **PDFC** (Pain, Data, Fit, Commitment) frameworks.

### Objection bank (facilitator selects 3-4 per round)

|   # | Objection                                                                         | Framework Hint                                                           |
|----:|:----------------------------------------------------------------------------------|:-------------------------------------------------------------------------|
|   1 | "AI security is premature. The technology is too new."                            | ACE — Challenge with market data: [high-risk GenAI prompts doubled in a year](https://www.checkpoint.com/cyber-hub/ai-security/ai-data-leakage-prevention/), from 2 to 4 percent (Check Point AI Security Report 2026) |
|   2 | "We already block ChatGPT. Problem solved."                                       | ACE — Challenge with shadow AI reality                                   |
|   3 | "Our DLP solution already covers this."                                           | ACE — Challenge with AI-specific gaps: DLP looks for sensitive data, not for prompt injection or a risky tool call of an agent |
|   4 | "We don't have budget for another security product."                              | PDFC — Quantify the Pain, then show Fit                                  |
|   5 | "Microsoft Purview is included in our E5 license."                                | ACE — Acknowledge the value, Challenge the scope: E5 covers Microsoft 365 and [Windows and macOS devices](https://learn.microsoft.com/en-us/purview/purview-billing-models). AI apps of other companies need [pay-as-you-go billing](https://learn.microsoft.com/en-us/purview/ai-other-apps). The full Agent 365 is [part of E7 or a separate subscription](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) |
|   6 | "We're waiting to see how the market matures."                                    | ACE — Explore what their competitors are doing                           |
|   7 | "Our developers say guardrails add latency."                                      | ACE — Acknowledge the concern, Challenge with data: for 1,000 characters with the default policy, 95 of 100 requests finish within [100 ms](https://docs.lakera.ai/docs/evaluation-overview). Offer to measure it with their own policy |
|   8 | "We tried an AI security product before and it created too many false positives." | ACE — Acknowledge the experience, Explore what they tried. Then offer a test in Detect mode with their own data: the documentation says that customers [typically see less than 0.5%](https://docs.lakera.ai/docs/api/guard) false positives at production scale, after calibration |
|   9 | "Our legal team says we can't log employee AI usage."                             | ACE — Explore the actual regulation, Challenge the interpretation: the [privacy settings](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/settings/privacy_and_data_retention_settings.html) control how long data is kept, and administrators [cannot read prompts by default](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/roles/roles.html). The decision stays with their legal team |
|  10 | "The board doesn't see AI security as a priority."                                | PDFC — Pain (what happens after a breach), Commitment (board engagement) |

### Rules

- Volunteer gets 60-90 seconds per objection
- Group scores each response: Strong / Adequate / Needs Work
- After 3-4 objections, rotate to a new volunteer

### Scoring criteria

| Criterion                                                | Strong | Adequate | Needs Work |
|:---------------------------------------------------------|:-------|:---------|:-----------|
| Acknowledged the objection without dismissing it         |        |          |            |
| Challenged with a specific fact or insight               |        |          |            |
| Asked an explore question that advanced the conversation |        |          |            |
| Maintained confident, consultative tone                  |        |          |            |

- Which objection was hardest to handle? Why?
- Which response got the best score? What made it work?
- Are there objections not on this list that you hear frequently? Add them for next time.

---

## Exercise 5: Final preparation (10 min)

Each participant identifies their next real customer meeting where AI security could come up. Complete the preparation template:

| Preparation Item                                                                           | Your Plan |
|:-------------------------------------------------------------------------------------------|:----------|
| **Customer name** (or type if confidential)                                                |           |
| **Industry**                                                                               |           |
| **Meeting context** (new prospect, existing customer, renewal, QBR)                        |           |
| **Product you will lead with** (Workforce AI Security / AI Guardrails / AI Agent Security) |           |
| **Why this product first?**                                                                |           |
| **Demo you will show** (Option A / B / C)                                                  |           |
| **Opening question you will ask**                                                          |           |
| **Objection you expect**                                                                   |           |
| **Your planned response to that objection** (using ACE)                                    |           |
| **Metric or proof point you will reference**                                               |           |
| **Desired outcome of the meeting**                                                         |           |

### Group feedback (5 min)

Each participant shares their plan in 60 seconds. The group provides:

- One thing that's strong about the plan
- One suggestion to improve it

- How confident do you feel positioning AI security compared to when Stage 5 started?
- What's the one thing you still need to learn or practice before your customer meeting?
- What resource from the programme will you reference most in the field?

---

## Self-study reflection questions

1. If you had to position Check Point AI Security in one sentence to a non-technical executive, what would you say?
2. What is the strongest competitive differentiator Check Point has in AI security today? Is it a product capability, an architectural advantage, or a strategic positioning?
3. Think about the last three customer conversations you had. In how many of them could AI security have been relevant? What would you have said differently with what you know now?
4. After completing Stage 5, what is the single most important thing you will do differently in your next customer meeting?

**Next step**

- [Program overview](../../../README.md)
- Back to [Stage 5](../README.md)
