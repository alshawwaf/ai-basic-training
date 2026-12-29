# Workforce AI Security

Employees already use AI tools, approved or not. Workforce AI Security shows you which ones, what data goes into them, and lets you allow, redact or block each case.

> **Stage:** 5  |  **Week:** 14  |  **Time:** 60 min  |  **Format:** Lecture + dashboard walkthrough

---

## Overview

Employees in most organisations already use AI tools: ChatGPT, Claude, Copilot, Cursor, and dozens more. This creates a new attack surface: sensitive data leaking to external AI services, shadow AI usage outside IT visibility, and compliance violations from unmonitored AI interactions.

Three numbers for a customer meeting:

- The average organisation runs **ten AI applications a month**, many of them without formal approval ([Check Point AI Security Report 2026](https://blog.checkpoint.com/ai-security/ai-security-threats-in-2026-insights-from-check-point-research/)).
- **4% of AI prompts are high risk**, about 1 in 25, up from 2% a year earlier. Most of that exposure comes from normal, approved use, not from attacks (same report). Its landing page also shows "1 in 17": that is one sector, Business Services, not the average. By May 2026 this sector had reached 1 in 14.
- In the UK, **31% of the people who use generative AI** do it without their employer knowing ([Deloitte survey of UK workers, 2026](https://www.deloitte.com/uk/en/issues/generative-ai/genai-workforce-survey-shadow-ai.html)).

**Workforce AI Security** answers this with visibility, governance, and data protection for employee AI usage. It comes in two packages. **Essentials** covers AI web applications. **Enterprise** adds desktop apps, coding assistants and MCP servers ([administration guide, introduction](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/introduction/introduction_to_workforce_ai_security.html)).

It replaces **GenAI Protect**, which Check Point stopped selling in 2026 ([support life cycle policy](https://www.checkpoint.com/support-services/support-life-cycle-policy/)). You still meet the old name in some guides and service addresses.

---

## What Workforce AI Security does

### The core problem

| Risk                              | Example                                                                    | Impact                                                                                                                             |
|:----------------------------------|:---------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------|
| **Data leakage**                  | Engineer pastes proprietary source code into ChatGPT                       | Intellectual property exposure. On a personal account the text can also be used to train the model, unless the user turns that off |
| **Shadow AI**                     | Sales team uses an unapproved AI tool for proposal generation              | No visibility, no policy enforcement, no audit trail                                                                               |
| **Compliance violation**          | Analyst uploads customer PII to an AI assistant                            | Possible GDPR or CCPA violation, regulatory penalties                                                                              |
| **Compromised AI extension**      | Employee uses a compromised AI extension that exfiltrates data             | Supply chain risk from third-party AI integrations                                                                                 |
| **Prompt injection via AI tools** | An AI assistant reads a web page with hidden instructions and follows them | The assistant leaks data or misuses the tools it can reach                                                                         |

The extension case is real: two Chrome extensions copied ChatGPT and DeepSeek chats and had more than 900,000 downloads ([OX Security](https://www.ox.security/blog/malicious-chrome-extensions-steal-chatgpt-deepseek-conversations)). On training: OpenAI uses personal chats by default, but not content from Business, Enterprise and Edu workspaces ([data controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq)).

### How it works

Workforce AI Security sits between employees and AI services. A component on the device, or the firewall, captures the interaction. Check Point's cloud analyses it, and the policy decides what happens next:

| Stage                  | What Happens                                                                              | Technical Detail                                                                                                                                                                                          |
|:-----------------------|:------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Discovery**          | Identifies the AI applications and agents in use across the organisation                  | Browser extension, desktop client, a read-only endpoint scan (Agentic Endpoint Discovery), integrations with SaaS platforms                                                                               |
| **Classification**     | Categorises each interaction — what data is being shared, what AI service is receiving it | Data types for PII, credentials, source code, financial and health data. They match patterns, keywords, dictionaries or templates. Context data types use AI to judge the meaning of typed or pasted text |
| **Policy enforcement** | Applies organisation-defined rules to each interaction in real time                       | Rules per user, group and application with 6 actions: Allow, Prevent, Redact, Detect, Block, Ask                                                                                                          |
| **Monitoring**         | Dashboards showing usage patterns, risk levels, top-risk users, sensitive data exposure   | Overview page, event log, reports, event forwarding to a SIEM                                                                                                                                             |

### Where it runs

What you can enforce depends on where the check happens:

| Where                           | What it covers                                                                                               | What it needs                                                                                                                          |
|:--------------------------------|:-------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------|
| **Browser extension**           | AI web applications: prompts, pasted text, file uploads                                                      | Essentials or Enterprise, on Windows, macOS or ChromeOS                                                                                |
| **Desktop client**              | Desktop AI apps, coding assistants, MCP servers and their tools                                              | Enterprise, on Windows 10 and later, or macOS 15 and later with Apple Silicon                                                          |
| **Security Gateway**            | Prompts and files sent to ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Claude, Grok and Perplexity          | R82.20 with HTTPS Inspection, the URL Filtering, Application Control and Content Awareness blades, and a Workforce AI Security licence |
| **Integration with the vendor** | Claude Enterprise, through Inference Hooks: Claude waits for an allow or deny before it processes the prompt | A Claude Enterprise plan                                                                                                               |

The integrations with the Claude Compliance API, Microsoft 365 Copilot and Cursor give visibility. They do not stop a prompt.

Does the customer run R82.10? The [announcement of that version](https://blog.checkpoint.com/securing-the-network/new-ai-security-and-elevated-zero-trust-across-the-hybrid-mesh-cloud-and-on-prem-firewalls/) already offered this control on the gateway, under the old name GenAI Protect. The R82.10 guides for management and gateway do not describe it, so ask Check Point before you promise it there.

Sources: [Workforce AI Security administration guide, 27 December 2026](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf) and [R82.20 Security Management guide](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/genai/workforce_ai_security.html). The guide is updated often, so check it again before a customer meeting.

### The six policy actions

| Action      | What It Does                                                                                           | When to Use                                            |
|:------------|:-------------------------------------------------------------------------------------------------------|:-------------------------------------------------------|
| **Allow**   | Permit the interaction without modification                                                            | Low-risk AI usage within approved tools                |
| **Prevent** | Stop the action. The submit option may be disabled too                                                 | High-risk data categories                              |
| **Redact**  | Remove or mask sensitive content before it reaches the AI service. Not available for files             | Allow the workflow but strip PII, credentials, or code |
| **Detect**  | Log the interaction and change nothing. Alerts to the security team are a separate setting in the rule | Monitoring mode during initial rollout                 |
| **Block**   | Reject the data and stop the action. In an access rule: keep the user out of the AI application        | Unapproved or high-risk AI tools                       |
| **Ask**     | Show a dialog. The user cancels, or continues with a written justification that is logged              | Moderate-risk interactions where user intent matters   |

Each kind of rule offers its own set of actions ([data protection actions](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/manage_interactions_chats/chats_policy_action_behavior.html), and the chapter "Manage Interactions" of the [administration guide](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf)):

- **Data protection** rules, for what people type, paste or upload: all six. The guide says that Redact is not supported for files. The [product page](https://www.checkpoint.com/ai-security/ai-workforce-security/) advertises redaction of files and images, so test it before you promise it.
- **Access** rules, for who may use which application: Allow, Ask, Block.
- **Toolsets and MCP** rules, for what agents may do: Allow, Block.
- **Security** and **content moderation** rules, for attacks and harmful content: Prevent, Detect.
- Rules on an **R82.20 gateway** are part of the Access Control policy. The [gateway guide](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/genai/workforce_ai_security.html) shows Drop, Ask and Inform there, and no Redact.

**Prevent or Block?** In a data rule both stop the data. The guide describes Prevent as the strict version: it can also disable the submit option. Access rules offer Block but not Prevent, and there Block keeps the user out of the whole application.

**Where to start?** The guide describes a **discovery mode**: allow access, set the data rules to Detect, read the events, then move rules to Ask, Block or Prevent ([control policy framework](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/control_policy_examples/control_policy_framework.html)).

---

## Dashboard walkthrough

The dashboard is the **Overview** page of Workforce AI Security in the Check Point Portal (formerly Infinity Portal). It gives one view of the monitored AI activity ([widget descriptions](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/overview/overview.html)):

### Key metrics

| Metric                             | What It Shows                                                                                                 | Why It Matters                                                                                           |
|:-----------------------------------|:--------------------------------------------------------------------------------------------------------------|:---------------------------------------------------------------------------------------------------------|
| **Top Applications**               | Total AI traffic and the four busiest applications, each with users, sessions, prompts and file uploads       | Volume baseline — is AI usage growing, stable, or declining?                                             |
| **Managed vs Unmanaged**           | Share of traffic on applications under an organisation licence, against personal or external ones             | Same tool, different risk: with an unmanaged account your company has no contract that protects its data |
| **Sensitive Data & Use Cases**     | The five most common sensitive data types and the top five use cases                                          | Shows which data is at risk and why people use AI                                                        |
| **Policy Enforcement**             | Share of sessions per action, such as Allow, Ask, Prevent and Block                                           | Shows whether policies are too permissive or too restrictive                                             |
| **Top-Risk Users**                 | Users with the most sessions on high-risk applications or agents                                              | Targeted coaching or policy adjustment                                                                   |
| **Application Risk by Usage**      | Risk-vs-usage matrix for each AI application. The risk level describes the application, not how people use it | Prioritise which apps to manage first                                                                    |
| **Top Used Agents by Invocations** | Pairs of AI platform and MCP server, with their session count                                                 | Visibility into autonomous AI workflows                                                                  |

### Top used agents

The last widget lists the busiest pairs of AI platform and MCP server, so you see which tool integrations are most active. This connects directly to Session 5.2, which covers the agents an organisation builds and deploys itself.

---

## Connecting to what you know

### From Stage 1 (classification)

Sensitive data detection is a **classification problem**, like the ones you solved in Stage 1. The input is text (a prompt, pasted text or a file). The output is a category: PII, source code, credentials, financial data, or safe. Part of the product does this with rules: patterns, keywords and dictionaries. The **context data types** use AI to judge the meaning of typed or pasted text, not of files ([data types classification](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/data_types/data_types_classification.html)).

The key difference from your Stage 1 phishing classifier: this check runs **inline at low latency**, because the user is waiting, and it handles **multi-label classification** (a single prompt can contain both PII and source code).

### From Stage 2 (anomaly detection)

The closest match is the **Dangerous Deviation** detector, which you can switch on for security rules. The guide says that it flags tool use that departs from the normal pattern ([security object settings](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/Objects/agent-guardrails-objects.html)). That sounds like Stage 2, but it is not a learned baseline. The [documentation](https://docs.lakera.ai/docs/agent-behavior-defense) of the detector in AI Guardrails explains it: a tool call is flagged when it is dangerous and neither the user nor the system prompt asked for it. Session 5.2 has the details.

Do not promise more than that. The guide of 27 December 2026 describes no automatic alert for unusual hours or a sudden spike in uploads. A change in usage appears as a trend marker on the dashboard, and a person has to read it. The risk level of an application describes the application itself.

### From Stage 4 (LLM understanding)

Understanding how LLMs process prompts — tokenisation, context windows, system prompts — is essential for understanding what data is at risk. When an employee pastes code into Claude, you now know that code becomes part of the conversation context and is sent to an external API. Workforce AI Security checks it before it reaches the AI service.

The check runs in Check Point's cloud, so expect the question "how long do you keep our prompts?". The retention period and the lowest risk level that is stored are settings in the portal ([privacy and data retention](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/settings/privacy_and_data_retention_settings.html)).

---

## Discussion questions

1. "If you deployed Workforce AI Security in your customer's environment today, what do you think the dashboard would reveal? More shadow AI than expected?"
2. "A customer says 'We just block all AI tools at the firewall.' What's the problem with that approach, and how does Workforce AI Security offer a better alternative?"
3. "Which of the six policy actions (Allow/Prevent/Redact/Detect/Block/Ask) would you recommend for a customer's first deployment? Why?"
4. "How would you explain the difference between Redact and Block to a CISO who doesn't want any data leaving the organisation?"

---

## Key takeaways

1. **Blocking AI is not a strategy.** Employees often find workarounds, and you see less of what they do. Governance with visibility is the sustainable approach.
2. **Sensitive data classification is ML in production**, next to pattern rules: the classification concepts from Stage 1, applied inline at scale.
3. **The dashboard tells a story** — learn to read it like a SOC analyst reads a SIEM. The metrics surface the risks; the policies address them.
4. **Managed vs Unmanaged is the critical metric.** The same tool is a different risk on a company licence and on a personal account, and policy can treat the two differently. You can't enforce policy on tools you can't see, so discovery comes before governance.

**Next step**

- [Discussion guide: five timed exercises](discussion_guide.md)
- [Session 5.2: AI Agent Security and MCP](../02_ai_agent_security/README.md)
- Back to [Stage 5](../README.md)
