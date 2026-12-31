# Dashboard Deep Dive

A dashboard shows 47,200 interactions, and the customer asks: "Is that bad?" The number alone cannot say. A dashboard becomes useful when you ask it a question, find the number that answers it, and name the next step. You read it the way an analyst reads a SIEM.

## What the Overview page shows

In the product, this is the **Overview** page in the Check Point Portal. Each widget answers one question ([overview](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/overview/overview.html)):

| Widget | Question it answers |
|:--|:--|
| **Top Applications** | Which four tools carry the most traffic, and are they managed? |
| **Sensitive Data & Use Cases** | Which data goes in, and what do people want to achieve? |
| **Top-Risk Users** | Who has the most sessions with high-risk tools? |
| **Policy Enforcement** | How often does each action fire, and what share of traffic is managed? |
| **Application Risk by Usage** | Which tool is both risky and popular? |
| **Top Used Agents** | Which pairs of AI platform and MCP server are busiest? |

Start with the matrix of risk and usage. The upper right corner holds the tools with high risk and heavy use, and that is where a policy changes most. One warning: the risk level describes the application, not the way people use it.

## How to read 30 days of data

The Explore page shows an invented company with 2,000 employees. Its numbers are not widgets of the product, but they are good for practice. Read them as a chain:

1. **Reach.** 812 people use AI, which is 41% of the company. At 47,200 interactions, that is about 58 per person a month.
2. **Exposure.** 1,340 events contained sensitive data. That is 2.8% of the traffic, or one in 35.
3. **Outcome.** 487 were redacted, 218 uploads were blocked, and in 635 cases the user gave a reason and went on.
4. **Blind spot.** Seven tools were unknown before, and 38% of the traffic runs through unmanaged applications.

The third line holds the story. 635 of 1,340 is 47%. Almost half of the sensitive events ended with the data going out, with a reason attached. Before you add a rule, read those reasons.

## Which numbers mislead

- **Totals.** More traffic can mean more risk or a successful rollout. Always divide: per user, per tool, per 100 prompts.
- **Trends in a short trial.** The product compares a period with the one before it. A trend for 30 days needs 60 days of data. In a 14-day trial you can show seven days against the seven days before.
- **Usage at night.** It looks suspicious and is often a team in another time zone. The figure becomes useful together with the department and the kind of data.
- **What is missing.** The page shows devices with the extension or the client. Low numbers in one department may mean that nothing is installed there.

For questions that the page does not answer, use the event list or forward the events to a SIEM. Usage by hour is one example.

## One number for each listener

The same data serves three people. The CISO wants the exposure and the next decision. The compliance officer wants proof that exceptions are logged. The head of IT wants to know which tool to license next. Pick one number for each of them and leave the others for questions.

> **Security angle:** Agree on privacy before the first login. The portal can store prompts, and employees have rights. Three settings help: how long data is kept, the lowest risk level that is stored, and whether prompt summaries are hidden ([privacy settings](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/settings/privacy_and_data_retention_settings.html)). In many European countries the works council wants to hear about this before the trial, not after it.

<!-- -->

> **Takeaway:** A metric without a question is decoration. Go from reach to exposure to outcome, and end with one decision.
