# Lab: The All-Microsoft Customer

You defend Check Point against two vendors the customer already pays. Time: 20 minutes in pairs: 4 to prepare, 6 for each round, 4 to talk about it. Alone, write down your answers to the three objections.

## The customer

The company has Microsoft 365 E5 and uses Zscaler as its web gateway. The person across the table says three things:

1. "We already pay for Purview. Why would we buy another tool?"
2. "Zscaler sees all our web traffic, AI included. Isn't that enough?"
3. "We want fewer vendors, not more."

## Step 1: Prepare with facts

State of December 2026. Read across, and mark the two cells that matter most for this customer.

| Capability | Microsoft | Zscaler | Check Point |
|:--|:--|:--|:--|
| Actions on a prompt | Audit, warn, block | Allow, caution, block, isolate | Allow, Ask, Detect, Redact, Prevent, Block |
| Needs | Extension, onboarded devices, pay-as-you-go for other AI sites | Traffic through its cloud, SSL/TLS inspection | Extension and client, or an R82.20 gateway with HTTPS Inspection |
| Guardrails for own apps | Prompt Shields API, Foundry on Azure | AI Guard for Apps | AI Guardrails, any model, cloud or self-hosted |
| Agents | Agent 365, Defender | AI Gateway, Endpoint AI Security | Inventory with risk rating (early access), MCP rules on devices |

Two limits of ours belong on your sheet: Redact does not work for files, and Workforce AI Security checks the responses of a few AI agents only. The sources are listed in the [overview](../README.md).

## Step 2: Play it (2 x 6 min)

One person is the customer and pushes with the three objections. The other answers each one in three moves:

1. **Acknowledge** what is true in it.
2. **Challenge** with one fact from the table.
3. **Explore** with a question the customer can check today.

Then switch roles.

The common mistake is to jump to move two. "Yes, but" sounds like an attack. Leave a pause after the first move.

## Check your result

Good answers to the three objections:

- **Purview:** "Keep it. It also covers ChatGPT, Claude and Gemini. Is the pay-as-you-go billing for them switched on? And who checks the prompts of the app you build yourselves?"
- **Zscaler:** "It reads prompts when SSL/TLS inspection is on. Is it on for AI sites? And may the prompts of your own app leave your data centre? AI Guardrails can run inside it."
- **Fewer vendors:** "Do you have Check Point gateways? With R82.20 and a Workforce AI Security licence they can enforce AI rules. That adds a licence, not a vendor." This only works if the answer is yes.

**To discuss:** Which question made the customer think? Which one could you not have answered yourself? Look that one up before your next meeting.
