# The AI Inventory

"How many AI systems do you run?" A customer says five. HR has software that began to sort applications after an update, and nobody told IT. The SOC has an agent with a tool server on somebody's laptop. Every step before this one needs a list: no class, no date, no owner without it. You cannot govern what you have not listed.

## Five kinds of entry

A list of applications is a start. An attacker, and an auditor, look at the parts behind them.

<div class="lecture-visual"><img src="/static/lecture_assets/gov_inventory.png" alt="An application, the alert desk, uses an agent that sorts alerts. The agent asks a model, calls a tool server that reaches the firewall and the users, and takes examples from a data set of old alerts. For each entry: owner, purpose, version, data."><div class="vis-caption">One application in the SOC makes five entries. Each has its own version, and often its own owner.</div></div>

Each entry answers five questions: What is it for? Who owns it? Which version runs? Which data does it touch? Whom can it affect? You built the agent part in the lesson AI Agent Security + MCP. The version question comes from the step Can You Trust This Model? in the lesson HuggingFace Pre-trained Models: a name without a fixed revision is no version.

## What discovery sees, and what you must ask

<div class="lecture-visual"><img src="/static/lecture_assets/gov_visible.png" alt="An iceberg. Above the water, found by discovery: AI tools on company devices, agents on connected platforms, MCP servers. Below the water, found only by asking: AI that came with an update, models inside your own programs, training data, purpose and owner."><div class="vis-caption">Discovery finds what runs where it can look. Purpose, owner and training data come from people. The sizes are not measured.</div></div>

Workforce AI Security and AI Agent Security fill [one shared agent inventory](https://docs.lakera.ai/docs/agent-security/discovery) with owner, model, tools and MCP servers, as far as each platform reveals them. Agents that nobody expected are often the most useful result. Models in the customer's own code, and AI inside bought software, are not on that list.

## The bill of materials for AI

You know the software bill of materials, the list of the parts in a program. An **AI bill of materials** adds models, data sets and their origin, in a form that a machine can read. Two formats exist today:

- **CycloneDX** describes models and data sets in its [ML-BOM](https://cyclonedx.org/capabilities/mlbom/).
- **SPDX** has [profiles for AI and for data sets](https://spdx.dev/learn/areas-of-interest/ai/) since version 3.0.

What belongs in it? In May 2026 the cyber agencies of the G7 published [minimum elements](https://www.cisa.gov/resources-tools/resources/software-bill-materials-ai-minimum-elements) in seven groups, among them models, data sets, infrastructure and security properties. They are a recommendation, not a duty. Ask a supplier for one, and note who has none.

## Posture management, the product category

**AI security posture management** (AI-SPM) is what the market calls tools that keep such an inventory up to date and check each entry for weak settings: a public model endpoint, an agent without login, a data set that everybody can read. It looks at the configuration, before anything happens. Run-time protection is a different job.

In our own documentation, discovery and risk assessment of agents are the [posture layer](https://docs.lakera.ai/docs/agent-security) of AI Agent Security, an early access release in December 2026. Say exactly that. It covers agents and their tools. For models and data in the customer's cloud, ask what their cloud security tool already shows.

## Test the list against real attacks

[MITRE ATLAS](https://atlas.mitre.org/) orders attacks on AI like ATT&CK. The release of [23 December 2026](https://github.com/mitre-atlas/atlas-data/releases/tag/v2026.12) holds 17 tactics, 141 techniques, 99 sub-techniques and 85 case studies. It covers agents: 151 of these 240 entries carry the label "Agentic AI", among them AI Agent Tool Poisoning. It grows every month, so quote the version.

Take one entry, choose two techniques that fit, and ask: would we notice?

## Five questions for a customer

1. Which AI systems make or prepare a decision about a person?
2. Who owns each one, by name?
3. Which came into the house with an update, without a project?
4. Which agents can change something, and through which tool servers?
5. When was the list last wrong, and who found out?

This lecture is orientation, not legal advice.

> **Security angle:** Treat a new entry like a new host in the network. It appears in a log, somebody asks who owns it, and without an answer it loses its access. For agents this means: no owner after 14 days, no credentials. The number is an example. The rule matters more than the number.

<!-- -->

> **Takeaway:** Discovery gives you the list, people give you the owner. An AI inventory is finished when every entry has a name that answers the phone.
