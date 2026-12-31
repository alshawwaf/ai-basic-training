# Hands-On Lab

A log query from an agent looks harmless: it only reads. But the answer goes to a model, and often to a company outside your network. In this lab you build an agent that investigates an IP address, and you see which data leaves on the way. This text explains the parts before you start them.

## What runs in the lab

The [cp-agentic-mcp-playground](https://github.com/alshawwaf/cp-agentic-mcp-playground) is a Docker lab. It is a private repository, so ask the program lead for access before the session.

| Part               | What it does                                                                  |
|:-------------------|:------------------------------------------------------------------------------|
| **n8n, Flowise**   | Two builders where you connect a model and tools to an agent                  |
| **14 MCP servers** | Check Point tools, from policy and logs to file checks                        |
| **MCP Gateway**    | One entrance in front of several MCP servers                                  |
| **`lab-chat`**     | The one model all agents use. You choose the provider during the setup        |
| **Langfuse**       | A trace of every run: which tool was called, with what, and what came back    |
| **Qdrant**         | A vector database, as in the lesson Retrieval-Augmented Generation            |

Without a model key the lab runs on a local Ollama model. Then nothing you ask leaves your computer for a cloud model, but Docker needs 16 GB of memory and answers are slow on a CPU.

## What one question sets in motion

You send "Investigate IP 203.0.113.45". The agent you build has two tools, and a run usually looks like this:

1. The model reads the question and asks for `reputation_ip`. The Reputation Service answers with a rating.
2. The model reads the rating and asks for `run_logs_query`. The Management Logs server answers with log lines.
3. The model reads both results and writes one paragraph with a verdict.

In this run the model is called three times for one question, and the text grows each time. In the third call it holds your question, the rating and all the log lines. Your system message names the goal, and the model picks the order. With another question it may skip the logs. That is the difference from a fixed SOAR playbook.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_three_calls.png" alt="Three calls of the model. Call 1 reads the question and asks for reputation_ip. Call 2 reads the question and the rating and asks for run_logs_query. Call 3 reads question, rating and log lines and writes the verdict."><div class="vis-caption">Every call sends the earlier text again and adds the newest result, which has the strong frame. The widths are a drawing, not a measurement.</div></div>

## Reading tools still have a blast radius

Almost all tools of the 14 servers read, and none of them changes a rule or installs a policy. Two servers do more:

- **Gateway Connection Analysis** starts a debug session, which can slow a gateway down.
- **Threat Emulation** uploads a file to the cloud.

For the others, the risk is what leaves. The Management server can read the whole policy: every rule, object and gateway. That is a map of the network. The Gateway CLI runs 26 fixed diagnostics and no free commands, so an attacker cannot use it as a shell, yet its answers show routes, cluster state and licences.

## The key behind the server

Each MCP server logs in to a Check Point product with an API key. Most servers offer only reading tools. The key does not know that: in other hands it can do whatever its permission profile allows. The server is a narrow door, and the key opens the building. The step Identity and Access for Agents shows what to use instead.

So limit both. Connect only the servers that the task needs, select single tools in the MCP node, and give the key the smallest [permission profile](https://sc1.checkpoint.com/documents/R82.10/WebAdminGuides/EN/CP_R82.10_SecurityManagement_AdminGuide/Security_Management/common/assigning_permission_profiles_to_administrators/assigning_permission_profiles_to_administrators.html) that still works.

> **Security angle:** Log lines are written by strangers. A user name in a failed login, a URL or a host name can hold any text, also an instruction. When your agent reads the logs, it reads what an attacker typed. Remember that when you look at the last exercise of the lab: the agent has no tool that can send data, and this is what protects you today.

<!-- -->

> **Takeaway:** "It only reads" is not the end of the question. Ask where the text goes that it reads, and what the key behind it could do.
