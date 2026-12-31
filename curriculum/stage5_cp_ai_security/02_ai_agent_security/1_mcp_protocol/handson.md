# Exercise: Choose the Smallest Set of Servers

The next lab runs 14 Check Point MCP servers. Here you decide which of them an agent needs, and you defend each choice. No lab access needed. Plan 15 minutes.

## The 14 servers in seven groups

The names are the ones the lab uses. The [lesson overview](../README.md) describes each server on its own line.

| Group               | Servers                                                      | What the tools do                              |
|:--------------------|:-------------------------------------------------------------|:-----------------------------------------------|
| **Policy**          | Management, HTTPS Inspection, Policy Insights                | Read rules and objects, suggest tighter rules  |
| **Logs**            | Management Logs                                              | Query connection and audit logs                |
| **Threats**         | Threat Prevention, Reputation Service                        | Read protections, check a CVE, an IP or a URL  |
| **Files**           | Threat Emulation                                             | Upload a file to the cloud, get a verdict      |
| **Gateways**        | Gateway CLI, Gaia, CPInfo Analysis, Gateway Connection Analysis | Read diagnostics. The last one starts a debug session |
| **Other firewalls** | Spark Management, SASE                                       | Read gateways, networks and users              |
| **Help**            | Documentation                                                | Answer questions about the products            |

## Step 1: Pick the minimum

Take the three agents from the exercise Rate Three Agents. Write down the servers each one needs, and one reason for each. Then write down which tools it needs that are not in the list, such as ticketing or email.

| Agent                     | Servers it needs | Why | Tools from elsewhere |
|:--------------------------|:-----------------|:----|:---------------------|
| **A: SOC triage**         |                  |     |                      |
| **B: Vulnerability scan** |                  |     |                      |
| **C: Compliance report**  |                  |     |                      |

## Step 2: Compare your answers

This is one good solution, not the only one.

- **Agent A:** Reputation Service and Management Logs. Add Management only if the triage has to explain why a rule matched. Ticketing and messaging come from elsewhere.
- **Agent B:** Threat Prevention, to see which CVEs a protection covers. The scanner and the asset list come from elsewhere.
- **Agent C:** Management, HTTPS Inspection and Management Logs, because the report covers rules and audit logs. The identity provider and email come from elsewhere.

If Management stands in all three rows, look again. It reads the whole policy, so three agents and three model providers would see all of it.

## Step 3: Find where the limit is enforced

"This agent only reads" is a wish until something enforces it. Sort these four from weak to strong, then compare.

1. The server marks its tool as read-only.
2. The agent is told in its system prompt to use only reading tools.
3. You select single tools in the agent, or in a gateway with an allow list.
4. The API key behind the server has a profile that cannot write.

The order is 2, 1, 3, 4. A prompt can be talked around. A label is only a claim by the server, and [the specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) tells clients not to rely on it for a server they do not trust. The key still holds when everything above it fails.

## Talk about it

- Explain MCP in 60 seconds to a customer who has never heard of it. Do not use the words protocol or JSON.
- An agent needs a tool that you left out. Who decides, and how long may that take?
