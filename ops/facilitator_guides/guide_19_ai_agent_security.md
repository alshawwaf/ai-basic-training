# Facilitator Guide — Session 6.3: AI Agent Security + MCP

> **Stage:** 6  |  **Week:** 15  |  **Content:** `stage5_cp_ai_security/02_ai_agent_security/`  |  **Total time:** 105 min
>
> **Steps of the lesson (6):** From Chat to Agents · MCP Protocol · Security Challenges · Hands-On Lab · Bridging Agents & Guardrails · Guardrails in a Workflow

---

## Pre-Session Checklist

- [ ] Read the six lectures, and the discussion guide for the exercises and their times (`discussion_guide.md` in the content folder)
- [ ] Verified Docker is installed and running on your machine; tested the cp-agentic-mcp-playground lab end-to-end (private repository, ask the program lead for access for you and the participants)
- [ ] Confirmed participants received the Docker setup instructions at least 1 week before this session
- [ ] Checked that participants finished Session 6.2 (AI Guardrails): the last two steps use its Guard API and its project
- [ ] Prepared the pre-recorded lab walkthrough video as backup for participants who cannot run Docker

---

## Session Flow

| Time | Section | Activity |
|------|---------|----------|
| 0:00 – 0:05 | Recap | Recap 6.2. Ask: "What was the most creative attack someone in your group designed against the guardrails — and what did it teach you about the product?" |
| 0:05 – 0:12 | Chat → Copilot → Agent | Walk through the evolution: Chat (human drives, AI responds) → Copilot (AI suggests, human approves) → Agent (AI acts autonomously). Ask: "Where on this spectrum are your customers today? Where will they be in 12 months?" |
| 0:12 – 0:20 | MCP deep dive | Explain the Model Context Protocol: what it is, how it connects agents to tools and data sources, and why it creates a new attack surface. Draw the parallel: "MCP is to AI agents what APIs are to web applications — and we know how that attack surface played out." |
| 0:20 – 0:30 | Agent security threats | Cover the threat categories: prompt injection through tool results, excessive permissions, data exfiltration via agent actions, and lateral movement between connected tools. For each threat, ask: "What's the blast radius if this agent is compromised?" |
| 0:30 – 1:10 | Hands-on lab | Run the cp-agentic-mcp-playground lab. Participants start the lab with 14 Check Point MCP servers, build an agent workflow in n8n, and review what the agent could do if it were compromised. The setup belongs before the session. Circulate and help with Docker issues in the first 5 minutes. |
| 1:10 – 1:35 | Bridging Agents & Guardrails | Participants put the AI Guardrails check from Session 6.2 in front of their agent, attack it, and look for the hole that one check leaves open: the result of a tool. The step Guardrails in a Workflow closes it and is homework. |
| 1:35 – 1:45 | Lab debrief + wrap-up | Debrief the lab: "What surprised you? What would you show a customer?" Preview Session 6.4: "Next session, you'll bring everything together — workforce security, guardrails, agent security and the AI factory — into a positioning that you can deliver to any customer." |

---

## Key Points to Emphasise

1. **Agents are not chatbots — they take autonomous action** — the fundamental shift is from AI that generates text to AI that executes tasks. An agent with access to your ticketing system, cloud console, and email can take actions with real-world consequences. Security must match the level of autonomy.
2. **MCP is the new attack surface** — the Model Context Protocol standardises how agents connect to external tools and data. Every MCP connection is a potential path for prompt injection, data leakage, or privilege escalation. Securing MCP connections is the agent-era equivalent of securing API endpoints.
3. **Ask the blast radius question for every agent** — before deploying or approving any AI agent, the security question is: "If this agent is fully compromised, what can it access and what can it do?" The answer determines the security controls required. Least privilege applies to agents just as it applies to users.

---

## Discussion Prompts

- "Think about a SOC workflow you'd want to automate with an agent. Now list every system that agent would need access to. What's the blast radius if that agent is compromised?"
- "A customer says 'We're using MCP to connect our AI assistant to Slack, Jira, and our cloud console.' What are the first three security questions you'd ask?"
- "How do you explain the difference between a copilot and an agent to a non-technical CISO in under 60 seconds?"

---

## Common Questions and Answers

**Q: What if the customer isn't using MCP?**
A: MCP is one protocol, but the pattern it represents — agents connecting to external tools — is universal. Whether the customer uses MCP, custom API integrations, or LangChain tool bindings, the security challenges are identical: controlling what the agent can access, monitoring what it does, and limiting blast radius. Position the solution around the pattern, not the protocol.

**Q: How does this relate to API security?**
A: API security protects the interface between applications. Agent security protects the interface between an autonomous AI and the tools it controls — which often includes APIs. The new dimension is that the "caller" is an AI making dynamic decisions, not a predictable application following coded logic. Traditional API security (rate limiting, authentication, schema validation) is necessary but not sufficient when the caller can be manipulated via prompt injection.

**Q: Is this only for Check Point agents?**
A: No. AI Agent Security finds agents on the platforms you connect, such as Microsoft Copilot Studio, Amazon Bedrock, Google Cloud, Salesforce Agentforce and n8n. For runtime protection, any application can send its prompts, tool calls and tool results to the Guard API, whichever framework it uses. Agents on employee devices, such as Claude Code or Cursor, belong to Workforce AI Security. The documentation calls AI Agent Security an early access release, so check its status before you promise a feature.

---

## Facilitator Notes

- The lab requires Docker pre-installed. Send setup instructions 1 week before the session, and ask everybody to run the setup the day before. Have the pre-recorded lab walkthrough ready for participants who can't run Docker — they should watch and follow along even if they can't execute hands-on.
- The Chat → Copilot → Agent evolution is critical for framing. Spend time here. Many participants (and their customers) conflate chatbots with agents. If participants don't internalise this distinction, the rest of the session won't land.
- During the lab, the most common issues are Docker networking and port conflicts. Have participants run `docker ps` at the start to confirm Docker is healthy. If someone is stuck for more than 3 minutes, pair them with a neighbour who has it working.
- The MCP deep dive can get abstract quickly. Anchor every concept to a concrete example: "Imagine an agent connected to your SIEM via MCP. A malicious log entry contains a prompt injection. The agent reads the log, follows the injected instruction, and sends the data out via another MCP tool." The Check Point MCP servers in the lab change no firewall rules, so do not use that as the example.

---

## Connections to Sales Conversations

- **When a customer says:** "We're automating SOC tasks with AI agents and need to make sure they're secure."
- **You can now say:** "The first question is: what's the blast radius of each agent? Let me show you how we find the agents on your platforms, rate their risk, and limit the tools they may call — so your agents can automate effectively without becoming a new attack vector."
