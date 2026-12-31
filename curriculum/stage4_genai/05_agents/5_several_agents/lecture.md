# Several Agents

A vendor shows a slide with twelve agents: a triage agent, a hunting agent, a reporting agent and so on. It looks like a full SOC team. Before you admire it, ask what the other eleven are for. Several agents can solve a real problem. They also cost more calls, and they add more places where something goes wrong.

## One leads, the others look things up

The usual design has an **orchestrator** and helpers. The orchestrator splits the job into parts and writes a task for each helper. Every helper is an agent loop of its own, with its own instructions, its own tools and an empty context.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_contexts.png" alt="On the left one agent with the logs of four addresses in one context. On the right four helpers with one log each, and an orchestrator that receives four short lines."><div class="vis-caption">Each colour is the log of one address. The single agent carries all of them to the end, the orchestrator gets four short reports.</div></div>

The separate context is the point. The logs stay with the helper, and only its report comes back. The price is that a helper knows only what the orchestrator wrote into its task. If the ticket says "never touch web-07" and the task does not, the helper cannot know it.

## What it costs, and when it pays

The lab investigates four addresses in three ways:

| Design | Model calls | Longest chain | Tokens sent |
|:--|--:|--:|--:|
| One agent | 13 | 13 | 10,211 |
| Orchestrator and helpers | 18 | 6 | 4,666 |
| Fixed workflow | 1 | 1 | 1,054 |

The helpers need more calls, but they work at the same time, so the longest chain is shorter. They also send fewer tokens here, because no call carries all four logs. With a prompt cache this advantage disappears: the single agent then costs about 1.1 cents and the team 1.2.

Do not expect savings in general. Anthropic reports that its [research system](https://www.anthropic.com/engineering/multi-agent-research-system) with several agents used about 15 times the tokens of a chat, and a single agent about 4 times. It also reports better results on broad research questions. Several agents fit when the parts are large, independent and can run in parallel. They fit badly when every part needs to know what the others found.

## Reliability multiplies

Suppose each step is right 95 times out of 100. That sounds good. Twenty steps in a row are all right with a chance of 0.95 multiplied by itself twenty times, which is 36%.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_chain.png" alt="Three falling curves over 30 steps: 99, 95 and 90 percent per step. At 20 steps the curve for 95 percent stands at 36 percent."><div class="vis-caption">The chance that no step goes wrong. The model assumes that every step counts, and that mistakes do not depend on each other.</div></div>

There are two ways out. Make the chain shorter, or check after each step. If a check catches each mistake and allows one more try, the lab reaches 95% for twenty steps. Good checks are plain code: does this address exist in the log, does the count match, does the ticket number exist?

## Agents that talk to other agents

MCP connects an agent to tools. For agents of different vendors there is a second protocol, **Agent2Agent** or A2A. An agent publishes an **agent card**, a JSON file that says what it can do. Others then send it a **task** and follow its state.

[Version 1.0](https://a2a-protocol.org/latest/) is the first stable one. In August 2026 the project [joined the Agentic AI Foundation](https://aaif.io/blog/a2a-joins-aaif), the home of MCP. For helpers inside your own program you need neither: a function call does the job.

## Often a workflow is better

A **workflow** has its steps in code. The model does only the parts that need language. In the lab, the three look-ups are always the same, so code runs them and the model writes one text at the end. That is one call instead of 13, with the same verdict.

[Anthropic's advice](https://www.anthropic.com/engineering/building-effective-agents) is to begin with the simplest solution. If you can draw the steps in advance, write a workflow. If the next step depends on what the last one found, use one agent. If one context becomes too full or the parts can run in parallel, add helpers.

One thing belongs into all three designs: a list of actions that wait for a person. Reading runs freely. Blocking an address or disabling a user stops until somebody approves it.

> **Security angle:** A person who sees fifty approval requests a day stops reading them. Ask only for actions that are hard to undo, and show what will change and why. Remember also that a helper's report is text from outside. An instruction that a helper read in a log can travel on to the orchestrator.

<!-- keeps the two boxes apart -->

> **Takeaway:** Start with a workflow, then one agent, then several. Each step up buys freedom with cost and risk, so it needs a reason that you can name.
