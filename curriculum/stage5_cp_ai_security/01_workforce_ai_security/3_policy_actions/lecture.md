# The Six Policy Actions

A developer asks an AI assistant to review a login script, and the script contains a password. You could block her, but she needs the review. You could let it pass, but then the password is gone. A policy action is the answer to "what happens now?", and Workforce AI Security has six of them. That gives you room between yes and no.

## What each action does

| Action | What happens to the data | Good for |
|:--|:--|:--|
| **Allow** | It goes through unchanged | Approved tools, harmless content |
| **Detect** | It goes through and an event is logged | The first weeks, new rules |
| **Ask** | The user cancels, or gives a reason and continues | Cases where the person knows best |
| **Redact** | It goes through without the sensitive parts | Prompts that work without the values |
| **Prevent** | It is stopped, and sending may be disabled | Credentials, regulated data |
| **Block** | It is rejected and the action stops | Tools you do not want at all |

Detect does not alert anyone by itself. Notifications are a separate setting in the rule. With Ask, the reason that the user types is logged, so every exception leaves a trace.

**Prevent or Block?** In a data rule both stop the data. The guide describes Prevent as the strict version, because it may also disable the submit option ([action behaviour](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/manage_interactions_chats/chats_policy_action_behavior.html)).

## Which rule offers which action

You do not get all six everywhere. The choice depends on what the rule is about:

| Rule about | Actions |
|:--|:--|
| **Access**: who may use which application | Allow, Ask, Block |
| **Data**: what people type, paste or upload | All six, but no Redact for files |
| **Tools and MCP**: what agents may do | Allow, Block |
| **Attacks and harmful content** | Prevent, Detect |

This explains a common surprise. Block in an access rule keeps the user out of the whole application. Block in a data rule stops one message, and the user can try again without the secret.

## When two rules match

Access comes first. If a person may not open an application, no data rule is needed for it.

Security and content moderation rules work like a firewall rule base: they are read from the top and the first match applies. The guide also uses rule order for data rules, for example to put the rule for the company account above the rule for all others.

If data protection, security and content moderation each find something in the same interaction, the strictest action applies. Detect in one policy does not weaken Prevent in another.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_strictest_action.png" alt="A decision path. Access rules ask whether the person may open the application; no stops here. If yes, data protection says Detect, security says Prevent and content moderation says Detect. The result is Prevent, the strictest of the three."><div class="vis-caption">An example with one interaction: two kinds of rules only want to log it, one wants to stop it. The strictest action wins, so the prompt is stopped.</div></div>

## Why you start with Detect

The guide calls the first phase **discovery mode**. An access rule allows the AI applications, and data rules for the most important kinds of data are set to Detect. Nobody is interrupted while you learn what is normal.

Then you read the events and move single rules to Ask, Block or Prevent ([control policy framework](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/control_policy_examples/control_policy_framework.html)). Agree on an end date with the customer. Detect protects nothing, and a rollout without a date stays there. One exception makes sense from the first day: stop credentials, because no honest task needs a real password in a prompt.

> **Security angle:** Ask is a control and a source of evidence. If 50 people a week justify the same exception, the rule is wrong or an approved tool is missing. If one person writes "test" 40 times, look at that person's events. Both patterns show up when you group the logged reasons by rule and by user.

<!-- -->

> **Takeaway:** Match the action to the damage: stop what must never leave, clean what can be cleaned, ask where the user knows best, and watch before you enforce.
