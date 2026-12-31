# AI Agent Security + MCP

An AI agent decides for itself which tool to call next. That makes every tool connection a permission to control. This lesson covers agents, the Model Context Protocol, the ways both are attacked, and how AI Guardrails fits around them.

> **Stage:** 6, CP AI Security | **Lesson:** 6.3 | **Time:** 120 min | **Format:** lectures, exercises and a Docker lab

## The seven steps

| Step                             | Read                                                  | Do                                                                              |
|:---------------------------------|:------------------------------------------------------|:--------------------------------------------------------------------------------|
| 1. From Chat to Agents           | [Lecture](0_chat_to_agents/lecture.md)                | [Rate three agents](0_chat_to_agents/handson.md)                                |
| 2. MCP Protocol                  | [Lecture](1_mcp_protocol/lecture.md)                  | [Choose the smallest set of servers](1_mcp_protocol/handson.md)                 |
| 3. Security Challenges           | [Lecture](2_security_challenges/lecture.md)           | [Attack the agent, convince the CISO](2_security_challenges/handson.md)         |
| 4. Hands-On Lab                  | [Lecture](3_hands_on_lab/lecture.md)                  | [An agent that investigates an IP address](3_hands_on_lab/handson.md)           |
| 5. Bridging Agents & Guardrails  | [Lecture](4_bridging_guardrails/lecture.md)           | [Put AI Guardrails in front of the agent](4_bridging_guardrails/handson.md)     |
| 6. Guardrails in a Workflow      | [Lecture](5_guardrails_in_a_workflow/lecture.md)      | [Two scans, and the one that is missing](5_guardrails_in_a_workflow/handson.md) |
| 7. Identity and Access for Agents | [Lecture](6_identity_and_access/lecture.md)           | [Write an access card for an agent](6_identity_and_access/handson.md)           |

Do the lesson [AI Guardrails](../03_ai_guardrails/README.md) first: steps 5 and 6 use its Guard API and its project. For a live session, the [discussion guide](discussion_guide.md) holds a timetable and the debrief.

## The 14 MCP servers of the lab

The names are the ones the lab uses. The servers come from [Check Point's MCP servers repository](https://github.com/CheckPointSW/mcp-servers), and the table says what their tools did in December 2026. The repository holds more servers than the lab runs, for example for Email Security and Check Point WAF.

| MCP server                  | What its tools do                                                                      |
|:----------------------------|:---------------------------------------------------------------------------------------|
| Management                  | Read policies, rules, objects and gateways, find rules without hits                    |
| Management Logs             | Query connection and audit logs                                                        |
| Threat Prevention           | Read profiles, IPS protections, indicators and IOC feeds, check a CVE                  |
| HTTPS Inspection            | Read HTTPS Inspection policies, rules and exceptions                                   |
| Policy Insights             | Show suggestions to tighten Access Control rules                                       |
| Reputation Service          | Look up the reputation of a URL, an IP address or a file hash                          |
| Threat Emulation            | Upload a file to the cloud, get a verdict and a report                                 |
| Gateway CLI                 | Run 26 fixed diagnostics, such as cluster state, routes and licences. No free commands |
| Gateway Connection Analysis | Start and stop a debug session for one connection, then read the result                |
| Gaia                        | Read interfaces, routing, DNS, DHCP and NTP settings                                   |
| CPInfo Analysis             | Analyse a CPInfo diagnostic file                                                       |
| Spark Management            | Read gateways, plans, administrators and users of Spark Firewall                       |
| SASE                        | Read regions, networks, gateways and applications of Check Point SASE                  |
| Documentation               | Answer a question from the Check Point documentation                                   |

## Where to look before a customer meeting

The product and the protocol change fast. These pages were opened in December 2026:

- **Product:** [AI Agent Security](https://docs.lakera.ai/docs/agent-security), its [platforms](https://docs.lakera.ai/docs/agent-security/connecting-platforms) and its [framework mapping](https://docs.lakera.ai/docs/agent-security/framework-mapping).
- **Agents on employee devices:** the [Workforce AI Security administration guide](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf).
- **Protocol:** the [MCP specification](https://modelcontextprotocol.io/specification/2026-07-28) and its security principles.
- **New incidents:** the quarterly [round-up of the OWASP GenAI Security Project](https://genai.owasp.org/2026/10/08/genai-and-agentic-ai-exploit-roundup-q3-2026/). Its authors say it is neither complete nor official.

> **Takeaway:** For every agent, ask what the worst would be if somebody else controlled it. The answer should be short.
