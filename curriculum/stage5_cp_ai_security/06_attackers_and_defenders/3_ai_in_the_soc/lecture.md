# AI in the SOC

A SOC lead has more alerts than hours. "Can AI take over the night shift?" is a fair question. A model can read every alert, which no team does today. Whether it may also close one, or act on it, is a different decision, and it needs numbers.

## What a model does well today

- **Summaries:** what happened, on which devices, in which order.
- **First triage:** which of these alerts should a person open first?
- **Questions in plain language:** "Show logins from new countries this week" becomes a query.
- **Drafts:** a detection rule, a report, a message to the user.

These jobs have something in common. The result is quick to check and costs little if it is wrong. In a [controlled trial](https://arxiv.org/abs/2511.13860), analysts with Microsoft's phishing agent found up to 6.5 times as many real threats per minute. The author works for the vendor, so treat the figure as a best case.

## The next claim: the agentic SOC

An agent goes further. It runs the loop you know from the lesson Tool Calling and Agents: fetch logs, judge, fetch more, decide. Independent tests show how much depends on the details.

<div class="lecture-visual"><img src="/static/lecture_assets/ad_triage_spread.png" alt="F1 score of three language models in five set-ups on the same 1,247 alerts. The scores spread from 0.37 to 0.95, and every model has set-ups that are far apart."><div class="vis-caption">Each dot is one way to run the same model on the same 1,247 alerts. F1 joins precision and recall in one number. Source: Alert-Bench, December 2026.</div></div>

In [this benchmark](https://arxiv.org/abs/2612.08243) the two GPT models closed at least a third of the attack alerts in the larger scenario, whatever the set-up. The third model, Claude Haiku 5.5, closed 5.3% at most in the set-ups that do not think again. Two results deserve a place in your head. Agents close attacks more often when their queries come back **empty**. And when an agent "thinks again", it usually turns a right verdict into a wrong one.

## Trust the evidence, not the tone

A good answer names the log lines, the query and the time, and you can open them. A bad one sounds just as sure. So ask for evidence with every verdict, and treat "I found nothing" as "I did not look in the right place" until you see the query.

There is a new weak spot too. Attackers write part of the logs. In [one test](https://arxiv.org/abs/2605.24421), orders hidden in log fields changed the summary of a small model in 96% of the attempts without a defence. With the best defences some still worked.

## Who approves what

<div class="lecture-visual"><img src="/static/lecture_assets/ad_signoff.png" alt="Path from sensors and trained classifiers to an alert, to an assistant that collects evidence, and then to one of three lanes: act and report for small reversible steps, a person approves for costly steps, and a person decides for what cannot be undone."><div class="vis-caption">The assistant prepares every case. How much a mistake costs, and whether it can be undone, decides who signs. A drawing, not a product.</div></div>

Blocking one domain is cheap to undo. Isolating a domain controller stops the company. This is the threshold from the lesson Logistic Regression again: the more a wrong action costs, the surer the machine must be.

Measure the gain with four numbers, before and after: time to a verdict, attacks closed by mistake, hours spent, and actions that had to be undone. The second one needs a person who looks at a random sample of the closed alerts. Without that sample nobody knows it.

## What Check Point calls it

| Name | What it does for the defender | Status, December 2026 |
|:--|:--|:--|
| [**ThreatCloud AI**](https://www.checkpoint.com/ai/threatcloud/) | More than 50 engines, AI and traditional, behind the products | In use |
| [**AI Assist**](https://www.checkpoint.com/ai/copilot/), formerly AI Copilot | Answers about policy, objects and logs, guided investigation | [Available](https://www.checkpoint.com/press-releases/check-point-launches-agentic-network-security-orchestration-platform-turning-months-of-manual-policy-work-into-minutes-of-verified-action/) |
| **Playblocks Agents** | Agents for automated actions | Early Availability in the May 2026 release |

Older guides still say Infinity AI Copilot. For its new agents, the May release says that people approve high-impact changes before they run.

The first line is the one you can explain best. The page lists document classifiers, similarity models, DNS tunnelling and user behaviour under anomaly detection. Those are the jobs of your classifiers from stage 1 and your anomaly scores from stage 2. A language model on top can explain and connect. Judging every link and file remains work for small, fast models like the ones you trained.

> **Security angle:** Ask every vendor, including us, three questions. Show me the evidence behind this verdict. Which actions run without a person, and how do I undo them? How many attacks did it close by mistake last month, and who counted? A vendor without the third number has not looked.

<!-- -->

> **Takeaway:** Let AI read everything, let it act where a mistake is cheap, and let a person sign where it is not. Then check a sample of what it closed.
