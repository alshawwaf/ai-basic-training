# From Framework to Control

"AI systems shall be resilient against attacks." No firewall rule follows from this sentence, and no auditor accepts it as an answer. Somebody has to turn it into something that a person does, and then into something that a person can show. That way always has the same three stops: requirement, control, evidence.

## Four functions that order the work

The [NIST AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) sorts all work on AI risk into four functions. The picture shows why the first one is different.

<div class="lecture-visual"><img src="/static/lecture_assets/gov_four_functions.png" alt="Three boxes in a row, joined by arrows into a loop: Map asks what the system is for and whom it can harm. Measure tests errors, bias and attacks. Manage decides, repairs, watches and switches off. Below, a wide box called Govern carries the other three."><div class="vis-caption">Govern is the ground under the other three: policy, roles, inventory, training. Map, Measure and Manage repeat for each system and after each change.</div></div>

**ISO/IEC 42001** covers similar ground as a list of things that an organisation must have. The [contents of the standard](https://www.din.de/de/mitwirken/normenausschuesse/nia/veroeffentlichungen/wdc-beuth:din21:376160445/toc-3516210/download) name them: an AI policy, roles, a risk assessment, an assessment of the impact on people, competence, documents, internal audits and a review by the management. Annex A adds a set of controls. A customer who runs ISO/IEC 27001 knows this shape already.

## How a sentence becomes proof

Take the requirement "resist attacks" from Article 15 of the EU AI Act. The control is a decision: we attack the application before each release, as in the lesson Testing and Red Teaming AI. The evidence has two halves.

<div class="lecture-visual"><img src="/static/lecture_assets/gov_evidence.png" alt="Three stops from left to right. The requirement, resist attacks, leads to the control, red teaming before each release. From there two arrows lead to two pieces of evidence: from a product, a report on which attacks got through; from people, who repaired it and who signed."><div class="vis-caption">A report alone shows that somebody tested. Only the second half shows that somebody acted on it.</div></div>

Three tests tell you whether something is evidence. It has a **date**. It has a **name**, the person who answers for it. And it could have turned out **differently**: a report that can never fail proves nothing.

## Where the products help, and where they stop

| Requirement | What a product brings | What stays with the customer |
|:--|:--|:--|
| Know which AI is in use | Discovery: Workforce AI Security, AI Agent Security | Owner and purpose |
| Rules for staff | Enforcement and events: Workforce AI Security | Writing and approving the policy |
| Logs | A log of each check: AI Guardrails | The log of the system, and how long it is kept |
| Resist attacks | Test report: AI Red Teaming. Checks at run time: AI Guardrails | Repair, new test, sign-off |
| Rate the risks | Rating of each agent's setup: AI Agent Security | Harm to people, the acceptable limit |
| Oversight, training, data quality | Nothing | All of it |

Read the last row aloud in a meeting. It is the most convincing one, because the customer expected you to leave it out.

Our own documentation works in the same way. The [framework coverage page](https://docs.lakera.ai/docs/agent-security/framework-mapping) for AI Agent Security has a column for the controls that belong to "your architecture". It maps the OWASP lists and refers to MITRE ATLAS. In December 2026 it still used the 2025 edition of the LLM list, and it named neither the EU AI Act nor ISO/IEC 42001. So do not promise a ready-made compliance report.

## The sentence you never say

"With this you are compliant" is wrong for every product in the market. Three things stand against it. A law judges the use, and you do not know every use. Several duties need a person with authority. And a configuration that nobody looks at is no control.

What you can say: "This gives you the evidence for these rows, and here are the rows it does not touch." This lecture is orientation, not legal advice.

> **Security angle:** Look at the logs before the auditor does. A guardrail log shows what was checked and what was flagged. Article 26 asks deployers of high-risk systems to keep the logs of the system itself, for at least six months. These are two logs. Ask where each one is stored, who can delete it, and whether it holds personal data that must go earlier.

<!-- -->

> **Takeaway:** A requirement becomes a control when somebody does it, and evidence when somebody can show it. A product fills one half of the page, the customer the other.
