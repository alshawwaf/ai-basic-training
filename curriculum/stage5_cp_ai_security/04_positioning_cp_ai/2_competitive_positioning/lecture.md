# Competitive Positioning

"Microsoft already does that." In most meetings the customer is right. The large vendors now have products for employees, for applications and for agents. If you say that a competitor has nothing, the customer checks, and you lose more than the point. You win on details, and on being right.

## The table is full

This is the market in December 2026, by what each vendor offers for the three concerns.

| Vendor | Employees | Own AI apps | Agents |
|:--|:--|:--|:--|
| **Microsoft** | Purview | Foundry guardrails, on Azure | Agent 365, Defender |
| **Zscaler** | Secure Access to AI | AI Guard | AI Gateway |
| **Palo Alto Networks** | AI Access Security | Prisma AIRS | Prisma AIRS, Cortex AES |
| **Cisco** | Secure Access | AI Defense | AI Defense |
| **Check Point** | Workforce AI Security | AI Guardrails | AI Agent Security |

LLM Guard, an open-source scanner for own apps, is still named in many projects. Its repository was [archived on 9 July 2026](https://github.com/protectai/llm-guard). You may also hear CrowdStrike Falcon Guardian, Amazon Bedrock Guardrails and Google Cloud Model Armor.

**Lakera is not a competitor.** It joined Check Point in October 2025, and Lakera Guard is now AI Guardrails.

## Accept first, then ask

The strong move has two parts. Say what the competitor does well, then ask a question that the customer can check.

- **Microsoft.** Purview also covers sites such as ChatGPT, Claude and Gemini. For these its guide asks for [pay-as-you-go billing](https://learn.microsoft.com/en-us/purview/ai-other-apps), and for most functions a browser extension and onboarded devices. Retention and eDiscovery work in Edge only, for four of the sites. Ask: is the billing on, and which devices and browsers are covered?
- **Zscaler.** The proxy is already in the path. DLP and prompt visibility need [SSL/TLS inspection](https://www.zscaler.com/resources/white-papers/ai-content-filtering-governance-practices-zscaler.pdf). Ask: is it on for AI apps, and which modules are in the contract?
- **Palo Alto Networks.** AI Access Security runs on firewalls the customer may own. Its guide says that it [does not scan or log responses](https://docs.paloaltonetworks.com/ai-access-security/getting-started/introducing-ai-access-security). Be careful with this one: Workforce AI Security checks the responses of a few AI agents only.
- **Cisco.** AI Defense runs in the cloud, in a VPC or on premises. It protects the customer's own AI; [employee use is Secure Access](https://www.cisco.com/c/en/us/products/collateral/security/ai-defense/ai-defense-ds.html). Ask: which of the two is on the table?

## What you can claim, and its limit

A claim with its limit is easier to believe than a claim alone.

| Your claim | The limit you add yourself |
|:--|:--|
| Three products for three concerns, plus AI Red Teaming | Others cover the same three areas |
| AI Guardrails works with any model, in our cloud or in your own data centre | The app has to call it, or a gateway does |
| AI rules can run on an R82.20 gateway | It needs HTTPS Inspection and own licences, and there is no single console for everything |
| One inventory for agents, with a risk rating | [Early access](https://docs.lakera.ai/docs/agent-security): check the customer's platforms first |

The fourth concern, the customer's own AI factory, has its own limit. The AI Factory Firewall sees what crosses the network card, and GPU-to-GPU traffic does not.

Your last advantage is not on any datasheet. You trained a classifier, you moved a threshold, you built a RAG pipeline. When a customer asks why a harmless prompt was flagged, you can answer.

> **Security angle:** Replace the feature battle with a test that is fair to everybody. The same 200 prompts of the customer, half harmless and half attacks, go to each product. Compare recall, false alarms and p95 latency, with the length of the text and the policy written next to the figure. A vendor who refuses has answered too.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_fair_test.png" alt="100 attacks and 100 harmless prompts go to each product with the same prompts and the policy noted. The attacks give the recall, the harmless prompts give the false alarms, and all 200 give the p95 latency."><div class="vis-caption">Why the test needs both halves: attacks alone would crown a product that flags everything. The harmless prompts show what that strictness costs.</div></div>

<!-- -->

> **Takeaway:** Never say that a competitor has nothing. Accept what is true, ask one question the customer can check, and offer a test side by side.
