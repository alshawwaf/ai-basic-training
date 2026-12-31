# The EU AI Act

An insurer sets prices with two models, one for cars and one for life insurance. The technology is the same. In the EU AI Act the second one is high risk, and the first is not on the list. The law sorts AI by what it is used for. So your first question is never "which model?", but "what does it decide, and about whom?"

## Four steps of risk

<div class="lecture-visual"><img src="/static/lecture_assets/gov_four_steps.png" alt="Four columns, each lower than the one before. Prohibited: reading the mood of staff, banned. High risk: sorting job applications, many duties. Transparency: a chatbot on a website, tell people. The rest: a spam filter, no extra duty."><div class="vis-caption">Four steps with one example each. A system can stand on two of them: a high-risk chatbot must also say that it is an AI.</div></div>

- **Prohibited (Article 5).** For example social scoring, reading emotions at work or in schools, and building face databases by mass collection from the internet.
- **High risk (Article 6).** Either AI in a regulated product, such as a medical device, or a use listed in **Annex III**: recruitment, credit scores, life and health insurance, education, critical infrastructure and more.
- **Transparency (Article 50).** People must learn that they talk to an AI. Deep fakes need a label.
- **The rest.** No extra duty for the system. Staff who work with AI need support to understand it, on every step (Article 4).

An entry in Annex III is not always the last word. A tool that does only a narrow preparatory task can be exempt, but not if it profiles people.

## Provider or deployer?

The **provider** develops a system, or has it developed, and offers it under its own name. The **deployer** uses it at work. Most of your customers are deployers most of the time.

For high-risk systems the provider carries the long list: risk management, data quality, documentation, accuracy, cyber security. The deployer has a shorter one in Article 26: follow the instructions, name a competent person for oversight, watch the operation, keep the logs for at least six months, inform staff.

The role can change. Whoever puts their own name on a high-risk system, or changes its purpose so that it becomes high risk, counts as the provider (Article 25).

**General-purpose models**, such as the large language models, have rules of their own. Their providers document the model, publish a summary of the training content and respect copyright. The largest ones also test for systemic risks and report serious incidents.

## The dates moved in July 2026

The [Digital Omnibus on AI](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng), Regulation (EU) 2026/1744, was signed on 8 July 2026, published on 24 July and entered into force on 27 July. It is law, not a proposal. It gave the high-risk rules more time and added a ninth ban.

<div class="lecture-visual"><img src="/static/lecture_assets/gov_dates.png" alt="A timeline from 2025 to 2028. Already in force today: eight bans and AI literacy, general-purpose models, transparency and the ninth ban. Still to come: high risk under Annex III in December 2027, and high risk in products in August 2028. Both moved to the right."><div class="vis-caption">The start of each group of rules, seen from 30 December 2026. The rings show the dates in the text of 2024, the arrows the move of July 2026.</div></div>

| Rules | Apply from |
|:--|:--|
| Eight bans, AI literacy | 2 February 2025 |
| General-purpose models | 2 August 2025 |
| Transparency | 2 August 2026 |
| Ninth ban: sexual deep fakes without consent, abuse material | 2 December 2026 |
| High risk, Annex III | **2 December 2027**, before 2 August 2026 |
| High risk, regulated products | **2 August 2028**, before 2 August 2027 |

Generators that were on the market before August 2026 had until 2 December 2026 to mark their output. The [Commission's page](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) shows the same dates.

## What a violation can cost

The limits stand in Article 99: up to **EUR 35 million or 7%** of worldwide yearly turnover for a banned practice, **15 million or 3%** for most other duties, **7.5 million or 1%** for wrong information to authorities. The higher amount counts. For small and medium-sized companies the lower one does.

This lecture is orientation, not legal advice. The class of a system is decided by the customer and their lawyer.

> **Security angle:** Article 15 names your field. High-risk systems must resist poisoned training data, manipulated inputs and attacks on confidentiality. Look at your own tools as well: recital 55 keeps pure cyber security components out of one high-risk group. But a tool that rates the behaviour of employees can land in another, "employment".

<!-- -->

> **Takeaway:** The use decides the class, and the class decides the date. Bans and transparency duties apply today, most high-risk duties from 2 December 2027.
