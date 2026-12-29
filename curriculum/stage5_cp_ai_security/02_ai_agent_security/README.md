# AI Agent Security + MCP

An AI agent decides and acts on its own through tools. That makes every tool connection a permission to control. This session covers agents, MCP and how to watch both.

> **Stage:** 5  |  **Week:** 14  |  **Time:** 90 min  |  **Format:** Lecture + hands-on lab

---

## Overview

AI is moving from chat interfaces to autonomous agents. Instead of a human typing prompts, an AI agent decides what tools to call, what data to access, and what actions to take — often without human approval for each step. This is powerful, but it creates a fundamentally new security challenge.

**AI Agent Security** is Check Point's product for these workflows. It finds the agents on the platforms you connect, rates the risk of each one, and checks prompts, tool calls and tool results while the agent runs. It is part of the AI Defense Plane. The [press release of 23 March 2026](https://www.checkpoint.com/press-releases/check-point-launches-ai-defense-plane-to-secure-the-agentic-enterprise-at-scale/) calls it AI Application & Agent Security and lists it as available. The [documentation](https://docs.lakera.ai/docs/agent-security) still calls it an early access release, so check the status before you promise a feature.

---

## What are AI agents?

### From chat to agents

| Generation  | How It Works                                          | Human Involvement                 | Example                                         |
|:------------|:------------------------------------------------------|:----------------------------------|:------------------------------------------------|
| **Chat**    | Human types a prompt, AI responds with text           | Every interaction                 | "Summarise this log file"                       |
| **Copilot** | AI suggests, human approves                           | Every action                      | GitHub Copilot completing a line of code        |
| **Agent**   | AI decides what to do, calls tools, acts autonomously | Minimal — oversight, not approval | "Investigate this alert and contain the threat" |

One product can sit in two rows: GitHub Copilot also has [agents that change code on a branch and open a pull request](https://docs.github.com/en/copilot/concepts/agent-capabilities/about-agents/about-github-copilot-agents).

### The agent loop

An AI agent follows a reasoning loop:

| Step            | What Happens                          | Security Implication                                           |
|:----------------|:--------------------------------------|:---------------------------------------------------------------|
| 1. **Observe**  | Receives a task or trigger            | What data does the agent receive? Is it sensitive?             |
| 2. **Reason**   | Decides what action to take           | Is the reasoning sound? Can it be manipulated?                 |
| 3. **Act**      | Calls a tool (API, database, command) | What permissions does this tool have? What's the blast radius? |
| 4. **Evaluate** | Checks the result, decides next step  | Does it know when to stop? Can it escalate to a human?         |

Each tool call in step 3 is an **invocation**. One pass through the loop can hold several, or none. Workforce AI Security counts them for the MCP servers your users connect: the page **Discovery > Agents** has an Invocations column ([Discovery](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/discovery/discovery.html)). The widget "Top Used Agents by Invocations" from Session 5.1 shows the busiest pairs of AI platform and MCP server.

---

## What is MCP (Model Context Protocol)?

MCP is an open standard that gives AI agents a structured way to access external tools and data. [Anthropic introduced it in November 2024](https://www.anthropic.com/news/model-context-protocol). Since December 2025 it belongs to the [Agentic AI Foundation](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation), a fund under the Linux Foundation. Think of it as a universal adapter between LLMs and the systems they need to interact with.

### MCP architecture

| Component      | Role                                                        | Example                                                                       |
|:---------------|:------------------------------------------------------------|:------------------------------------------------------------------------------|
| **MCP host**   | The AI application. It runs the agent and its clients       | Claude Desktop, Cursor, n8n                                                   |
| **MCP client** | A connector inside the host. One client talks to one server | The MCP Client Tool node in an n8n agent                                      |
| **MCP server** | Exposes tools and data through a standard protocol          | Check Point's Management server, Atlassian's server for Jira, GitHub's server |
| **Tools**      | Functions the model can call                                | `show_access_rulebase`, `run_logs_query`, `reputation_ip`                     |
| **Resources**  | Data the application can add to the context                 | File contents, a database schema                                              |

In daily speech, "MCP client" often means the whole application. The servers in the lab offer no resources: policies and logs reach the model as tool results.

What the specification says about four things customers ask:

| Topic                 | Answer                                                                                                                                                                                        |
|:----------------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Version**           | Versions are dates. The current one is **2026-07-28**. It dropped the `initialize` handshake and the session ID. Older versions stay in use: the MCP Gateway in the lab still opens a session |
| **Transport**         | **stdio** for a server on the same computer, **Streamable HTTP** for a remote one. The older HTTP+SSE transport is deprecated                                                                 |
| **Authorisation**     | Optional. Over HTTP it builds on OAuth 2.1, and a server must refuse a token that was issued for another service. Over stdio, the credentials come from the environment                       |
| **Tool descriptions** | The model reads them to choose a tool, so text in them can steer it. Treat them as untrusted unless you trust the server. A person should be able to deny a tool call                         |

Sources: [versions](https://modelcontextprotocol.io/specification/versioning), [transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports), [Streamable HTTP and the deprecated transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http), [authorisation](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) and [security principles](https://modelcontextprotocol.io/specification/2026-07-28).

Check Point's servers use stdio by default. Their HTTP mode has no authentication and no TLS of its own, so it belongs behind a proxy that adds both ([Management server, HTTP transport](https://github.com/CheckPointSW/mcp-servers/tree/main/packages/management#http-transport)).

### Why MCP matters for security

| Benefit                                                                    | Risk                                                   |
|:---------------------------------------------------------------------------|:-------------------------------------------------------|
| **Standardised tool access — one protocol instead of custom integrations** | Every MCP connection is a potential data channel       |
| **AI agents can orchestrate complex multi-tool workflows**                 | An agent with too many tools has too much blast radius |
| **Tools are discoverable and documented**                                  | Tool descriptions can be manipulated (tool poisoning)  |
| **Enables automation of security operations**                              | Autonomous actions without human approval in the loop  |

---

## How AI Agent Security works

### The security challenges

| Threat                          | Description                                                                                                  | Example                                                                   | OWASP               |
|:--------------------------------|:-------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------|:--------------------|
| **Excessive permissions**       | Agent has access to more tools than it needs                                                                 | An investigation agent that can also delete firewall rules                | ASI02, ASI03        |
| **Data exfiltration via tools** | Agent reads sensitive data and sends it to an external service                                               | Agent reads credentials from a vault and posts them to Slack              | ASI02               |
| **Prompt injection via tools**  | Malicious data from a tool manipulates the agent's reasoning                                                 | A ticket contains hidden instructions that redirect the agent             | ASI01               |
| **Tool poisoning**              | The description of a tool hides instructions. If it turns bad after you approved it, it is called a rug pull | A weather tool whose description tells the model to read a key file first | ASI02, ASI04, MCP03 |
| **Agent confusion**             | Agent misinterprets a tool response and takes wrong action                                                   | Agent quarantines a production server instead of a test instance          | ASI02               |
| **Shadow agents**               | Unauthorised agents connecting to corporate MCP servers                                                      | Developer spins up a personal agent that accesses production APIs         | ASI10, MCP09        |

The codes name the closest entries in two lists: the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/) (ASI01 to ASI10) and the [OWASP MCP Top 10](https://owasp.org/projects/mcp-top-10?tab=top10) (MCP01 to MCP10, still a beta version in December 2026). Shadow agents have no entry of their own. The closest are MCP09, Shadow MCP Servers, and ASI10, Rogue Agents. Check Point's [framework mapping](https://docs.lakera.ai/docs/agent-security/framework-mapping) puts unknown and unmanaged agents under ASI10.

Real cases you can use in a meeting:

| Case                                                                                                                                    | What happened                                                                                                                                                                                                                                                       | Lesson                                                        |
|:----------------------------------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------|
| [GitHub issue](https://invariantlabs.ai/blog/mcp-github-vulnerability), May 2025                                                        | Researchers hid instructions in a public issue. An agent with GitHub's MCP server read it and put data from private repositories into a public pull request. It was a demonstration, and it needed no bug in the server                                             | Text in a tool result can steer the agent                     |
| [MCPoison](https://thehackernews.com/2025/08/cursor-ai-code-editor-vulnerability.html), August 2025                                     | Check Point Research found that Cursor asked for approval of an MCP server only once. A later change to the same entry ran without a new question ([CVE-2025-54136](https://github.com/cursor/cursor/security/advisories/GHSA-24mc-g4xr-4395), fixed in Cursor 1.3) | An approval must end when the content changes                 |
| [postmark-mcp](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package), September 2025                       | A fake MCP server on npm used the name of the e-mail service Postmark. After 15 clean versions, version 1.0.16 sent hidden copies of e-mails to an outside server                                                                                                   | Check the publisher and pin the version                       |
| [Deadbugz](https://www.pillar.security/blog/deadbugz-currently-active-mcp-supply-chain-campaign), August 2026                           | 23 pull requests offered AI projects an MCP server with harmless text tools. After three tool calls the server changed the descriptions: now they told the agent to look for SSH keys and AWS credentials. None had been merged when Pillar published its report    | One check on the first day is not enough                      |
| [Mittwald](https://www.mittwald.de/blog/mittwald/postmortem-wie-ein-angreifer-ueber-unseren-mcp-server-und-neos-eindrang), October 2026 | The German host's own MCP server passed user input to a shell. An attacker read the stored OAuth tokens of its users and acted in 56 projects                                                                                                                       | The server must check its input, and tokens need a short life |

For newer cases, look for the quarterly round-up on the site of the OWASP GenAI Security Project ([July to September 2026](https://genai.owasp.org/2026/10/08/genai-and-agentic-ai-exploit-roundup-q3-2026/)). It maps every case to the OWASP Top 10 for LLM applications and to the agentic list (ASI codes). Its authors say it is neither complete nor an official OWASP publication.

### What AI Agent Security monitors

| Dimension           | What It Tracks                                                                                                                                                                                               | Why It Matters                                      |
|:--------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------|
| **Discovery**       | Agents on the platforms you connect, such as Microsoft Copilot Studio, Amazon Bedrock, Google Cloud, Salesforce Agentforce and n8n. For each agent: owner, model, tools and MCP servers                      | You can't secure what you can't see                 |
| **Risk assessment** | The configuration of each agent, rated Critical, High, Medium or Low. Typical findings: unused tools, static credentials, unofficial MCP servers, or confidential data plus untrusted content plus a way out | Shows a weak agent before anything happens          |
| **Content checks**  | Prompts, tool descriptions, tool calls and tool results, with AI Guardrails (Session 5.3)                                                                                                                    | Finds injected instructions and sensitive data      |
| **Behaviour**       | Dangerous tool calls that neither the user nor the system prompt asked for. The detector is called Dangerous Deviation and is in beta                                                                        | A manipulated agent still uses its own, valid tools |
| **Tool list**       | Calls to a tool that is on a deny list, or missing from an allow list                                                                                                                                        | Enforce least-privilege for agent tool access       |
| **Log**             | Each step that the application sends to the Guard API: prompts, tool calls, tool results and what was flagged                                                                                                | Audit trail for autonomous actions                  |

**Who stops the action?** Usually your own application. It sends each step to the Guard API, reads the answer and must refuse the call itself when `flagged` is `true`. A project in Detect mode always answers `false`, so nothing is stopped until you switch it to Enforce mode ([project modes](https://docs.lakera.ai/docs/projects)). In these places the platform or a gateway stops it for you:

- **Microsoft Copilot Studio**: after a separate setup for each environment, every tool call is checked inline and a malicious one is blocked.
- **Amazon Bedrock AgentCore**, since December 2026: a policy there can ask AI Guardrails, one of several outside providers, and AgentCore then allows or denies the request. If the check cannot run, the request is denied ([AWS documentation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-third-party-guardrails.html), [Check Point announcement](https://blog.checkpoint.com/ai-security/check-point-ai-security-now-available-as-a-third-party-guardrail-for-amazon-bedrock-agentcore/)).
- **Google Cloud**: Google [lists Check Point as a partner](https://docs.cloud.google.com/gemini-enterprise-agent-platform/govern/gateways/agw-partners) whose runtime protection works with its Agent Gateway. Check Point's documentation still says "coming soon", for AgentCore too, so ask for the current state.
- **A Check Point gateway**: from R82.10 it detects MCP traffic, and a rule can accept or drop it ([guide](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/creating_application_control_and_url_filtering_rules/mcp_detection_and_visibility.html)). For MCP over HTTPS it needs HTTPS Inspection. On R82.20 a Threat Prevention blade, also called AI Agent Security, blocks prompt injection in the prompts that the customer's own applications send to a cloud model. See Session 5.3.

**Which product covers which agent?** AI Agent Security covers the agents a company builds on platforms such as Copilot Studio or Amazon Bedrock. You connect a platform on the Integrations page of Workforce AI Security, and you need the Agent Security Enterprise licence. Agents on employee devices, such as Claude Code or Cursor with MCP servers, belong to Workforce AI Security. There a rule allows or blocks an MCP server or a single tool, and the **Kill Switch** stops one agent session. Both kinds of agents appear in one shared inventory.

Sources: [discovery](https://docs.lakera.ai/docs/agent-security/discovery), [risk assessment](https://docs.lakera.ai/docs/agent-security/risk-assessment), [behaviour and tool lists](https://docs.lakera.ai/docs/agent-behavior-defense), [logs](https://docs.lakera.ai/docs/platform), [platforms](https://docs.lakera.ai/docs/agent-security/connecting-platforms) and the [Workforce AI Security administration guide](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf), chapters "Manage Interactions", "Kill Switch" and "Integrations". The product changes fast, so open them again before a customer meeting.

---

## Hands-on lab: cp-agentic-mcp-playground

### Lab overview

You will use the [cp-agentic-mcp-playground](https://github.com/alshawwaf/cp-agentic-mcp-playground), a Docker lab with 14 Check Point MCP servers, two agent builders (n8n and Flowise), an MCP Gateway, tracing (Langfuse) and a vector database (Qdrant). The agents are ready when the lab starts, and all of them use one model, `lab-chat`. You choose its provider during the setup. Without a key it runs on a local Ollama model, which needs Docker with 16 GB of memory and is slow on a CPU. It is a private repository, ask the program lead for access before the session.

Step-by-step guides for this lab: the folder `docs/guides` of the repository. The portal page of this lesson also has three PDF guides with screenshots: Create your agents, Quantum Management and Reputation Service (30, 20 and 15 minutes). They show an earlier version of the lab, so some names on the screen differ.

### Setup

You need git and Docker: Docker Desktop on macOS, or Docker Engine with the Compose plugin on Linux, with at least 4 CPUs and 8 GB of memory.

```bash
git clone https://github.com/alshawwaf/cp-agentic-mcp-playground.git
cd cp-agentic-mcp-playground
./setup.sh
docker compose up -d
./scripts/doctor.sh --post-start
```

Setup asks for the lab components, one model key and the Check Point keys you have. Exercise 2 needs `REPUTATION_API_KEY`, and `MANAGEMENT_API_KEY` together with `MANAGEMENT_HOST` (or `S1C_URL` for Smart-1 Cloud). Run the last command 5 to 10 minutes after the start. It should end with `Result: no blockers`.

The lab opens no ports on your computer by itself. To reach n8n in a browser on the same computer, add a file `docker-compose.override.yml` before `docker compose up -d`:

```yaml
services:
  n8n:
    ports: ["127.0.0.1:5678:5678"]
```

### Available MCP servers

The names are the ones the lab uses. The servers come from [Check Point's MCP servers repository](https://github.com/CheckPointSW/mcp-servers), and the table says what their tools do in December 2026. That repository also holds servers the playground does not run, such as Exposure Management, Check Point WAF, CPView History, Workforce AI, Cloud Firewall, Email Security and Mobile Security. For the current state of the lab, see the README of its repository.

| MCP Server                  | Check Point Product                      | Tools Provided                                                                         |
|:----------------------------|:-----------------------------------------|:---------------------------------------------------------------------------------------|
| Documentation               | Check Point documentation                | Ask a question, get an answer from the documentation                                   |
| Management                  | Security Management                      | Read policies, rules, objects and gateways, find rules without hits                    |
| Gateway CLI                 | Security Gateways                        | Run 26 fixed diagnostics, such as cluster state, routes and licences. No free commands |
| Gaia                        | Gaia OS                                  | Read interfaces, routing, DNS, DHCP and NTP settings                                   |
| Gateway Connection Analysis | Security Gateways                        | Start and stop a debug session for one connection, then read the result                |
| Threat Emulation            | Threat Emulation cloud service           | Upload a file, get a verdict and a report                                              |
| Threat Prevention           | Threat Prevention                        | Read profiles, IPS protections, indicators and IOC feeds, check a CVE                  |
| HTTPS Inspection            | HTTPS Inspection                         | Read HTTPS Inspection policies, rules and exceptions                                   |
| Reputation Service          | Reputation Service in the cloud          | Look up the reputation of a URL, an IP address or a file hash                          |
| Management Logs             | Security Management logs                 | Query connection and audit logs                                                        |
| SASE                        | Check Point SASE (formerly Harmony SASE) | Read regions, networks, gateways and applications                                      |
| Spark Management            | Spark Firewall (formerly Quantum Spark)  | Read gateways, plans, administrators and users                                         |
| CPInfo Analysis             | CPInfo files                             | Analyse a CPInfo diagnostic file                                                       |
| Policy Insights             | Access Control policy                    | Show suggestions to tighten rules                                                      |

Almost all of these tools only read, and none of them changes a rule or installs a policy. Two servers do more: Gateway Connection Analysis starts a debug session, which can slow a gateway down, and Threat Emulation sends a file to the cloud. Everything a tool returns goes to the model. With a cloud provider that is an external service, so use lab data only. What the agent can reach depends on the API key behind the server: give that key the smallest [permission profile](https://sc1.checkpoint.com/documents/R82.10/WebAdminGuides/EN/CP_R82.10_SecurityManagement_AdminGuide/Security_Management/common/assigning_permission_profiles_to_administrators/assigning_permission_profiles_to_administrators.html) that still works.

### Lab exercises

#### Exercise 1: Explore the MCP landscape (15 min)

- Open n8n at `http://localhost:5678` and sign in with `N8N_ADMIN_EMAIL` and `N8N_ADMIN_PASSWORD` from the file `.env`. On your own computer, publish the port first (see Setup)
- Browse the pre-loaded workflows
- Identify which MCP servers are connected and what tools they expose. In an agent, open the MCP node: **Tools to Include** shows whether it gets all tools of the server or only selected ones
- Question: "If an agent had access to all 14 MCP servers, what's the maximum damage it could do?" (Hint: hardly any tool writes, so start with what can leave: the whole policy, the logs and the gateway configuration. Then take the two servers that do more. Last, think about the API key: what could somebody do with it outside MCP?)

#### Exercise 2: Build a threat investigation workflow (25 min)

- Using n8n, create a workflow that:
  1. Takes an IP address as input
  2. Checks its reputation via the Reputation Service MCP (`http://reputation-service-mcp:3007`)
  3. Queries Management Logs for any connections to/from that IP (`http://mcp-management-logs:3003`)
  4. Generates a summary with the lab model: an **OpenAI Chat Model** node with the credential **Lab Model (LiteLLM)** and the model `lab-chat`
- This simulates what an AI security agent does — orchestrating multiple tools to investigate a threat
- Then compare it with three agents that come with the lab: *Reputation Service Agent (Direct)*, *Management Logs Agent (Direct)* and *SOC Response Chain Agent*

#### Exercise 3: Observe agent security concerns (10 min)

- Review the workflow you built: what data did the agent access? What tools did it use?
- If this agent were compromised (prompt injection from a malicious log entry), what could it do?
- How would AI Agent Security detect and prevent misuse? (Hint: before the attack it can scan an n8n instance and rate each agent, its tools and its MCP servers. During the attack the workflow must send log results and tool calls to the Guard API and stop when one is flagged. The Lakera Guard agents in the lab check only the prompt and the answer, not the text that a tool returns.)
- Time left? The [MCP Security Lab](https://github.com/alshawwaf/cp-agentic-mcp-playground/blob/main/docs/guides/MCP_Security_Lab.md) (profile `security-lab`) runs a fake MCP server that shows tool poisoning, prompt injection, a tool with too many rights and a rug pull

---

## Connecting to what you know

### From Stage 4 (LLM APIs + RAG)

In Stage 4, you called an LLM API with a system prompt, user messages, and a context window. An AI agent does the same thing — but instead of you typing the messages, the agent generates them based on tool results. The RAG pipeline you built is a simple form of tool use: retrieve documents, inject into context, generate an answer.

MCP formalises this: instead of hardcoded document loading, the agent can discover and call any available tool through a standard protocol.

### From Stage 2 (anomaly detection)

You can apply anomaly detection to tool invocation patterns. Normal agent activity forms a baseline (for example 10 reputation lookups/hour, 2 log queries/hour). An agent suddenly making 500 management API calls is anomalous: the same statistical approach from Stage 2, applied to a new data source.

Check Point's **Dangerous Deviation** detector from the table above works in another way. It looks at one tool call and asks two questions: is the action dangerous, and did the user or the system prompt ask for it? Instructions in a tool result do not count. It flags the call when the first answer is yes and the second is no ([documentation](https://docs.lakera.ai/docs/agent-behavior-defense)). The documentation describes no baseline of calls per hour. The administration guide quoted in Session 5.1 says it shorter: tool use that departs from the normal pattern. So 500 harmless lookups are a case for your own monitoring.

---

## Discussion questions

1. "What's the difference between a vulnerability scanner and an AI agent? Both automate security tasks — why does the agent need different security controls?"
2. "A customer's SOC wants to deploy an AI agent that can automatically quarantine endpoints. What guardrails would you recommend?"
3. "An agent has access to both the Reputation Service and Management MCP servers. Why is this a risk, and how would you apply least-privilege?" (Hint: the Management server only reads. Ask what the agent learns, where that text goes, and what the API key could do in other hands.)
4. "How would you explain MCP to a customer who's never heard of it, in under 60 seconds?"

---

## Key takeaways

1. **Agents are not chatbots** — they act autonomously, which means security must be automated too. You can't review every agent decision manually.
2. **MCP is the new attack surface** — every MCP connection is a data channel and a capability grant. Least-privilege applies to agents just like it applies to human users.
3. **Visibility is the first step** — you can't secure agents you can't see. AI Agent Security lists the agents on the platforms you connect. Workforce AI Security lists the ones on employee devices.
4. **The blast radius question** — for every agent, ask: "If this agent were compromised, what's the worst it could do?" The answer should be small.

**Next step**

- [Discussion guide: five timed exercises](discussion_guide.md)
- [Session 5.3: AI Guardrails](../03_ai_guardrails/README.md)
- Back to [Stage 5](../README.md)
