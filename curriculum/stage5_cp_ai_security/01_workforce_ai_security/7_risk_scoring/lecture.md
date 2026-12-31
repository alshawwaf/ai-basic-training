# Risk Scoring

An employee who sent 15 prompts a day sends 150 today and uploads 40 files. Is that a leak, or a deadline? A risk score cannot answer this. It can put this person at the top of a list of 2,000, so that somebody looks. This step builds such a score. It is a teaching model and not a screen of the product.

## From events to one number

You start with the events that the product can forward to a SIEM. From them you build features per user and day, as in the lesson Feature Engineering. The model in Explore uses five, and each one adds up to 20 points:

| Feature | Points | Full 20 points at |
|:--|:--|:--|
| **Daily prompts** | 2 for every 10 above 15 | 115 prompts |
| **Sensitive data** | 1 for every 5% | 100% |
| **AI apps** | 4 for each above 2 | 7 apps |
| **After hours** | 1 for every 5% | 100% |
| **File uploads** | 2 for each file | 10 files |

Take a busy but honest user: 80 prompts, 8% sensitive, 4 apps, 25% after hours, 3 uploads. The points are 13, 1.6, 8, 5 and 6, together 34. A user with 150 prompts, 70% sensitive, 8 apps, 85% after hours and 40 uploads gets 20, 14, 20, 17 and 20, together 91.

## Where a simple sum goes wrong

Now test an odd case. A normal user sends 15 prompts a day, uses two apps, works a little in the evening, and every single prompt contains sensitive data. The score is 22. Fifty uploaded files on an ordinary day give 23. Both land near the bottom, although either could be the worst event of the month.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_four_scores.png" alt="Four stacked bars on a scale from 0 to 100. A day far from normal in every habit scores 91, a busy but honest day 34, a day with 50 file uploads 23, and a day on which every prompt is sensitive 22."><div class="vis-caption">Each colour is one feature and can fill at most 20 points. The two worst single events, at the bottom, score less than the busy but honest user.</div></div>

The reason is the equal weights. Each feature is capped at 20, so no single one can raise an alarm. In a real score you would weigh sensitive data more, or add a rule beside the score: any upload of 50 files is reviewed, whatever the sum says.

## Normal is personal

The model compares everybody with one baseline of 15 prompts. A better model compares people with themselves. In the step The Scaling Problem you measured distance in standard deviations, and the same idea works here:

| User | Usual prompts a day | Today | Deviations above normal |
|:--|:--|:--|:--|
| Developer | 80, give or take 10 | 95 | 1.5 |
| Accountant | 10, give or take 3 | 40 | 10 |

The developer sends more than twice as many prompts, yet the accountant is the one to look at. Security teams know this approach as UEBA, user and entity behaviour analytics. It needs a few weeks of history, and it learns bad habits as normal if they were there from the start.

## What the product does today

Be exact with the customer. The Overview page lists **Top-Risk Users**, the people with the most sessions on high-risk applications or agents. That is a count, not a learned score. The guide of December 2026 describes no automatic alert for odd hours or a sudden rise in uploads.

For agents there is a detector called **Dangerous Deviation**. The guide says it finds tool use that departs from the normal pattern ([security objects](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/Objects/agent-guardrails-objects.html)). The documentation of the same idea in AI Guardrails is more precise: it flags a dangerous tool call that neither the user nor the system prompt asked for ([Agent Behavior Defense](https://docs.lakera.ai/docs/agent-behavior-defense)). So do not describe it as a baseline that learns per user.

> **Security angle:** Combine the score with things AI usage cannot show. The same 50 files mean little in a campaign week and much in the week after a resignation. Useful neighbours are the HR leaver list, large downloads from the file server, and a first sign-in from a new device. The runbook starts with a conversation, not with an accusation.

<!-- -->

> **Takeaway:** A score sorts people for review. It measures how unusual a day was, and only a person can find out why.
