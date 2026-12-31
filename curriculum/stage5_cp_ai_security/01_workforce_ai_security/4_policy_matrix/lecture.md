# Policy Matrix Builder

"May our staff use AI?" has no useful answer. "May finance paste a forecast into ChatGPT?" has one. A policy matrix breaks the large question into many small ones: kinds of data in the rows, tools in the columns, one action in each cell. A CISO can read it in a minute, and an administrator can turn it into rules.

## How to fill a matrix

Work through the rows, not the cells. Start with the kinds of data that need the same answer everywhere, then spend your time on the few that depend on the tool.

| Data | Company account | Private account or unknown tool |
|:--|:--|:--|
| **Credentials** | Prevent | Block the tool |
| **Customer data** | Redact | Block the tool |
| **Source code** | Ask | Block the tool |
| **General questions** | Allow | Block the tool |

Read the table from left to right and one thing stands out: the account changes the answer more than the brand of the tool. In the right column one access rule does all the work, so you need no data rules there.

This is a starting point, not a law. A law firm may prevent customer data altogether. A company without approved tools cannot block the right column yet, because nothing would be left to work with.

## How a cell becomes a rule

A rule needs five things: **who** (everybody or a group), **which application**, **which event** (prompt, paste or upload), **which data types** and **which action**. A cell gives you the application, the data and the action. You still have to choose the people and the events.

The event matters more than it looks, because each one has limits ([rule guide](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/manage_interactions_chats/create_chats_policy_rule.html)):

- **Paste** rules work in the browser only.
- **Upload** rules work in the browser and in the ChatGPT and Claude desktop apps.
- **Redact** does not work for files. For uploads, choose Ask or Prevent instead.

## Why the order of rules matters

Suppose you want ChatGPT with the company account and nothing else. The guide builds this from two data rules:

1. Managed ChatGPT, identified by the organisation ID: Allow.
2. ChatGPT in general: Block or Prevent.

The second rule also covers the company account. Only the order makes the pair work, as in a firewall rule base: the narrow rule stands above the broad one. Think this through for credentials too. If the Allow rule stands first, a password on the company account may pass, so put the rule for credentials above both and test it.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_rule_order.png" alt="Two rule bases for the same prompt, a password in ChatGPT on the company account. With the Allow rule for managed ChatGPT on top, the password may pass. With the credentials rule on top, it is stopped. In both, rules 2 and 3 are not read."><div class="vis-caption">The same three rules in two orders. Only the rule on top decides about this prompt, and it is the order that saves the password.</div></div>

## What a matrix cannot promise

The data rules are described for chat-based AI services. A coding assistant such as GitHub Copilot is governed through rules for agents and their tools. The rule form in the portal does not list Copilot, so its client is set through the API. Before you fill a Copilot column with data actions, test which of them you can apply.

A second trap is strictness. A matrix full of Block looks safe on a slide and pushes people to their phones. A matrix full of Allow is popular and protects little. Judge it by one question per cell: what does the user do next?

> **Security angle:** Treat the matrix as you treat a rule base. Every exception gets an owner and an end date, and once a quarter you compare the matrix with the events. A cell set to Ask that is always confirmed should become Allow, or the reasons show that it should be Prevent. A cell without any event in 90 days may point to a rule that never matches.

<!-- -->

> **Takeaway:** Decide per kind of data and per account, put the narrow rule above the broad one, and test each cell before you promise it.
