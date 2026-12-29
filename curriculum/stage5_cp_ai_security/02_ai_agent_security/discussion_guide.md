# Discussion Guide — Session 5.2: AI Agent Security + MCP

> **For facilitators and self-study.** Read the [session text](README.md) first. Then use these exercises during the live session, or work through them on your own.
>
> The 90 minute session also holds the lecture and a 50 minute lab, so all five (70 minutes) do not fit. Do exercise 4 (lab debrief) live, 10 minutes, and give the others as homework.

---

## Exercise 1: Agent risk assessment (15 min)

For each of the three agent scenarios below, analyse the tools it needs, its blast radius if compromised, and the least-privilege controls you would apply.

### Agent A: SOC triage agent

- **Purpose:** Receives alerts from SIEM, enriches with threat intelligence, assigns severity, creates tickets, and escalates critical incidents to on-call analysts.
- **Integrations:** SIEM (read), threat intel feeds (read), ticketing system (read/write), messaging platform (write), firewall (read).

### Agent B: Vulnerability scanner agent

- **Purpose:** Runs scheduled scans against internal infrastructure, correlates findings with CVE databases, prioritises by asset criticality, and generates remediation tickets.
- **Integrations:** Scanner tool (execute), asset inventory (read), CVE database (read), ticketing system (read/write), configuration management (read).

### Agent C: Compliance reporting agent

- **Purpose:** Pulls audit data from multiple sources, checks against regulatory frameworks (PCI-DSS, HIPAA, SOX), generates compliance reports, and flags gaps.
- **Integrations:** Log management (read), identity provider (read), configuration management (read), document storage (read/write), email (write).

Fill in the table for each agent:

| Dimension                                | Agent A: SOC Triage | Agent B: Vuln Scanner | Agent C: Compliance |
|:-----------------------------------------|:--------------------|:----------------------|:--------------------|
| **Tools needed** (list all)              |                     |                       |                     |
| **Blast radius if compromised**          |                     |                       |                     |
| **Most dangerous permission**            |                     |                       |                     |
| **Least-privilege controls**             |                     |                       |                     |
| **What should it NEVER have access to?** |                     |                       |                     |
| **Human-in-the-loop checkpoints**        |                     |                       |                     |

**Discussion:**

- Which agent has the largest blast radius? Why?
- Where did you place human-in-the-loop checkpoints? What was your reasoning?
- How does the principle of least privilege apply differently to AI agents versus human users?

---

## Exercise 2: MCP mapping exercise (15 min)

The playground lab from this session runs 14 Check Point MCP servers. The names are the ones the lab uses, and the capabilities follow [Check Point's MCP servers repository](https://github.com/CheckPointSW/mcp-servers):

|  # | MCP Server                  | Capability                                                                              |
|---:|:----------------------------|:----------------------------------------------------------------------------------------|
|  1 | Management                  | Read policies, rules, objects and network topology                                      |
|  2 | Management Logs             | Query connection and audit logs                                                         |
|  3 | Threat Prevention           | Read Threat Prevention policies, profiles, indicators and IOC feeds, check a CVE        |
|  4 | HTTPS Inspection            | Read HTTPS Inspection policies, rules and exceptions                                    |
|  5 | Policy Insights             | Suggest ways to tighten Access Control policies                                         |
|  6 | Gateway CLI                 | Run fixed diagnostics on gateways: hardware, networking, high availability, performance |
|  7 | Gateway Connection Analysis | Start and stop a debug session for one connection, then read the result                 |
|  8 | Gaia                        | Read the networking and interface settings of Gaia OS                                   |
|  9 | CPInfo Analysis             | Analyse CPInfo diagnostic files                                                         |
| 10 | Documentation               | Search Check Point product documentation                                                |
| 11 | Threat Emulation            | Upload files to the cloud service and get a malware verdict                             |
| 12 | Reputation Service          | Look up the reputation of URLs, IPs and files                                           |
| 13 | Spark Management            | Read gateways, plans, administrators and users of Spark Firewall                        |
| 14 | SASE                        | Read regions, networks, gateways and applications of Check Point SASE                   |

### Task

For each of the three agents from Exercise 1, select the **minimum** set of MCP servers required. Fill in the table and justify every inclusion and exclusion.

| MCP Server                      | Agent A: SOC Triage | Agent B: Vuln Scanner | Agent C: Compliance | Justification |
|:--------------------------------|:--------------------|:----------------------|:--------------------|:--------------|
| 1. Management                   |                     |                       |                     |               |
| 2. Management Logs              |                     |                       |                     |               |
| 3. Threat Prevention            |                     |                       |                     |               |
| 4. HTTPS Inspection             |                     |                       |                     |               |
| 5. Policy Insights              |                     |                       |                     |               |
| 6. Gateway CLI                  |                     |                       |                     |               |
| 7. Gateway Connection Analysis  |                     |                       |                     |               |
| 8. Gaia                         |                     |                       |                     |               |
| 9. CPInfo Analysis              |                     |                       |                     |               |
| 10. Documentation               |                     |                       |                     |               |
| 11. Threat Emulation            |                     |                       |                     |               |
| 12. Reputation Service          |                     |                       |                     |               |
| 13. Spark Management            |                     |                       |                     |               |
| 14. SASE                        |                     |                       |                     |               |
| **Total servers**               |                     |                       |                     |               |

Mark each cell: **R** (Read only), **RW** (Read/Write), **X** (Execute), or **--** (No access).

Know this before you start:

- None of the 14 has a tool that changes a configuration, so you will not need **RW** here.
- Server 7 starts a debug session and server 11 uploads files: mark those two **X**.
- The 14 do not cover ticketing, messaging, e-mail, a scanner or an identity provider. Write down which other tools each agent needs for that.

**Discussion:**

- Which agent needed the fewest servers? Which needed the most? Does that correlate with risk?
- Did any server appear in all three agents? Is that a concern?
- How would you enforce the distinction between Read and Read/Write at the MCP level? (Hint: not with the label. A server can mark a tool as read-only, but [the specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) tells clients not to trust such annotations from an unknown server. Look at the rights of the API key, the tools you select in the agent, and an allow list in a gateway. A server can help too: Check Point's [Workforce AI server](https://github.com/CheckPointSW/mcp-servers/tree/main/packages/workforce-ai) hides its write tools until you set `WRITE_MODE=true`.)
- What happens if an agent needs a capability you didn't include? What's the approval process?

---

## Exercise 3: Attack the agent (15 min)

Switch to the attacker's mindset. For each agent from Exercise 1, brainstorm at least two realistic attack vectors. Consider these categories:

| Attack Category                        | OWASP        | Description                                                                                                                 |
|:---------------------------------------|:-------------|:----------------------------------------------------------------------------------------------------------------------------|
| **Prompt injection via tool response** | ASI01        | Malicious content embedded in data returned by a tool (e.g., a SIEM alert containing crafted text that redirects the agent) |
| **Excessive permissions**              | ASI02, ASI03 | The agent has more access than needed, and an attacker exploits the extra surface area                                      |
| **Data exfiltration channel**          | ASI02        | The agent's write permissions are used to send data to an attacker-controlled destination                                   |
| **Confused deputy**                    | ASI03        | The agent is tricked into using its legitimate permissions for illegitimate purposes                                        |
| **Supply chain compromise**            | ASI04        | A tool or MCP server the agent depends on is compromised, or its description changes after you approved it                  |
| **Memory and context poisoning**       | ASI06        | An attacker plants false data in the agent's memory, documents or context, and later decisions build on it                  |

The codes are entries of the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/). The [session text](README.md) lists real cases for some of these categories.

Fill in the table:

| Agent        | Attack Vector | Category | Impact | Detection Difficulty (H/M/L) |
|:-------------|:--------------|:---------|:-------|:-----------------------------|
| SOC Triage   |               |          |        |                              |
| SOC Triage   |               |          |        |                              |
| Vuln Scanner |               |          |        |                              |
| Vuln Scanner |               |          |        |                              |
| Compliance   |               |          |        |                              |
| Compliance   |               |          |        |                              |

**Discussion:**

- Which attack vector did the group consider most realistic in today's threat landscape?
- Which would be hardest to detect?
- How does AI Agent Security address each of these attack categories? Compare your answer with Check Point's [framework mapping](https://docs.lakera.ai/docs/agent-security/framework-mapping):
  - Prompt injection: Prompt Defense on inputs, tool descriptions and tool results, plus the Dangerous Deviation detector (beta).
  - Excessive permissions, exfiltration, confused deputy: the risk assessment shows the weak setup, the Tool Allow/Deny List limits what the agent can call, Dangerous Deviation flags a dangerous call that nobody asked for.
  - Supply chain: the risk assessment flags unofficial, unknown or vulnerable MCP servers. The mapping names no runtime control for it.
  - Memory and context poisoning: documents and tool results can be screened before the agent uses them.
  - In every category the customer's own design does part of the work.
- Are there attack vectors unique to AI agents that don't apply to traditional automation (scripts, SOAR playbooks)?

---

## Exercise 4: Lab debrief (10 min)

After completing the cp-agentic-mcp-playground lab, discuss the following as a group:

### Individual reflection (3 min)

Write brief answers to these questions:

1. What surprised you most during the lab?
2. What was the most powerful workflow you built or observed?
3. What was the biggest security concern you noticed?
4. If you were a SOC analyst using this daily, what would you want added?

### Group discussion (7 min)

| Topic                                      | Key Takeaways |
|:-------------------------------------------|:--------------|
| Most powerful use case demonstrated        |               |
| Biggest security concern identified        |               |
| How this compares to traditional SOAR      |               |
| What customers would be most impressed by  |               |
| What customers would be most worried about |               |

**Discussion:**

- How would you demo this to a customer without overwhelming them?
- What guardrails would a customer want before deploying this in production?
- How does the lab experience change how you would position AI Agent Security?

---

## Exercise 5: Customer pitch (15 min)

### The scenario

A customer's CISO says:

> "We're not using AI agents yet, so AI Agent Security isn't relevant to us. Maybe in a year or two."

### Task, Part 1: Discovery (5 min)

Before responding, develop discovery questions that would reveal whether AI agents are already in use without the CISO's knowledge. Fill in the table:

| Discovery Question                                                                           | What It Reveals                                                                                             | Likely Answer |
|:---------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------|:--------------|
| "Are any of your teams using GitHub Copilot or similar code assistants? Also in agent mode?" | Coding agents that edit files and run commands are already in the environment                               |               |
| "Does your SOC use any automation that makes decisions without human approval?"              | SOAR playbooks. With fixed steps they are not agents, but check whether an AI step already picks the action |               |
|                                                                                              |                                                                                                             |               |

### Task, Part 2: Response (5 min)

Role-play the conversation. One person plays the CISO, the other responds. The responder should:

1. Validate the CISO's perspective — don't dismiss it
2. Ask 2-3 discovery questions from your table
3. Reframe: even if the CISO hasn't deployed agents, their vendors, partners, and employees may already be using them
4. Connect to a concrete risk the CISO cares about
5. Position AI Agent Security as preparation, not reaction. Start with visibility: Workforce AI Security shows the AI apps and MCP servers on employee devices, and AI Agent Security scans the platforms where teams build agents. The [documentation](https://docs.lakera.ai/docs/agent-security) calls AI Agent Security an early access release, so check its status before you offer it

### Debrief (5 min)

- What discovery question was most effective at shifting the CISO's thinking?
- How is this objection similar to "we don't need cloud security because we're not in the cloud" from the early years of cloud adoption?
- What's the difference between "we're not using agents" and "we don't know if agents are being used"? (Hint: which of the two can the CISO prove, and with what data?)

---

## Self-study reflection questions

1. How do AI agents differ from traditional automation (scripts, SOAR playbooks) in terms of security risk? What's genuinely new?
2. Why is the Model Context Protocol (MCP) significant for security? How does standardised tool access change the control surface?
3. Think about your own organisation's automation. Which existing workflows could become AI agents in the next 12 months? What controls would they need?
4. If an AI agent causes a security incident (e.g., it miscategorises a critical alert as low-severity and a breach follows), who is responsible? How should accountability work?

**Next step**

- [Session 5.3: AI Guardrails](../03_ai_guardrails/README.md)
- Back to [Stage 5](../README.md)
