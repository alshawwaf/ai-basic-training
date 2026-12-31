# Identity and Access for Agents

At 02:14 an account is deleted. The log names an administrator, and she was asleep. Her agent did it, with her token. Nothing was hacked. So ask whose rights an agent uses, and keep them small.

## A borrowed token or an identity of its own

| | It borrows the user's token | It has its own identity |
|:--|:--|:--|
| **What it may do** | Everything the user may do | What you grant to this agent |
| **What the log shows** | Only the user | The agent, and ideally the user too |
| **How you stop it** | Lock the user out | Switch off one agent |
| **What goes wrong** | Far too many rights | The confused deputy |

A **confused deputy** has valid rights and uses them for the wrong person. An assistant may read the salary list because it serves HR. An intern asks politely, and gets the list.

The way out needs both identities. In [delegation](https://www.rfc-editor.org/rfc/rfc8693.html#section-1.1), one token names the person and the agent that acts for them. The server then allows only what both may do. If the agent wears the user's identity instead, nobody can tell the two apart. The standard calls that impersonation.

<div class="lecture-visual"><img src="/static/lecture_assets/agid_two_tokens.png" alt="Above, a borrowed token: the administrator's eight rights pass through the agent, and the log says admin-07. Below, delegation: a small token with two rights names the agent soc-helper and the person admin-07, and the log names both."><div class="vis-caption">The same task, twice. Above, the log cannot tell person and agent apart. Below, the token is smaller and names both.</div></div>

## Small scopes, a person and a log

Give each tool one narrow right, called a scope: `rules:read`, not `admin`. Let the token end after minutes, not months. Then a stolen token opens one door for a short time.

This matters because nobody counts these accounts by hand any more. In a [survey for Palo Alto Networks](https://www.paloaltonetworks.com/idira/identity-security-landscape-report) in 2026, companies had 109 machine identities for every person, AI agents included. It is a vendor's figure, and others count differently.

Let a person approve what cannot be undone: a deletion, a payment, a mail to customers. Show them the exact action, and ask rarely, or they click without reading.

Log four things for each call: which agent, on whose behalf, which tool with which scope, and who approved.

## What MCP asks of a remote server

The [current specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) is dated 2026-07-28. Authorisation is still optional. If a server offers it over HTTP, it should follow these rules, based on a draft of OAuth 2.1:

- The server **must** say which login service it trusts.
- The client **must** name the server it wants the token for, and the server **must** refuse a token made for another one.
- The server **must not** pass the client's token on to the system behind it. It gets a separate one.
- Tokens **should** be [short-lived](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations), and a client **should** ask only for the scopes it needs.

<div class="lecture-visual"><img src="/static/lecture_assets/agid_mcp_login.png" alt="Client, login service, MCP server and the system behind it. 1: the client calls without a token and gets 401. 2: the client asks the login service for a token for this server. 3: it calls with token A. 4: the server uses a different token B for the system behind it. Passing token A on is crossed out."><div class="vis-caption">Four steps to a remote tool, simplified. Token A is valid for one server only. No other server that keeps the rules accepts it.</div></div>

A local server over stdio has no such login. It takes its key from the computer it runs on.

## When agents work together

You know memory and several agents from the lesson Tool Calling and Agents. Four names from the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/) belong here:

| Risk | What it means here |
|:--|:--|
| **ASI03 Identity and Privilege Abuse** | A manager agent hands all its rights to a helper |
| **ASI06 Memory & Context Poisoning** | A false note today steers a decision next week |
| **ASI07 Insecure Inter-Agent Communication** | A stranger poses as a colleague agent |
| **ASI08 Cascading Failures** | One wrong verdict, and five agents act on it |

The answers repeat: own identity, small scopes, checks between agents, and a stop when something spreads.

## What Check Point covers today

**AI Agent Security** flags missing logins, static credentials and tools that can write, and a tool list limits calls. Its [mapping](https://docs.lakera.ai/docs/agent-security/framework-mapping) leaves identity management and least privilege to the customer. In December 2026 it was still an [early access release](https://docs.lakera.ai/docs/agent-security).

**Workforce AI Security** has [rules](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf) that allow or block a tool of an MCP server for users and groups. Neither replaces the identity provider.

> **Security angle:** Ask the customer to switch off one agent, now, without locking out a person. If that is impossible, the agent has no identity of its own. Then ask for yesterday's log line of that agent.

<!-- -->

> **Takeaway:** Treat an agent like a new colleague from an agency: its own badge, few doors, a short contract, and a second signature for what cannot be undone.
