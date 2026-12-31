# Lab: The Hot Seat and Your Next Meeting

You answer objections under time pressure, play the factory customer, and leave with a plan for a real meeting. Time: 25 minutes in a group. Alone, answer aloud and record yourself.

## Step 1: The hot seat (10 min)

One person sits in front. The others read out objections, one at a time. You have 60 seconds for each: acknowledge, challenge, explore. Change the person after three.

| Objection | A fact you can use |
|:--|:--|
| "We already block ChatGPT." | Private phones and laptops are outside the block |
| "It is too early for AI security." | High-risk prompts [doubled in a year](https://www.checkpoint.com/cyber-hub/ai-security/ai-data-leakage-prevention/), from 2 to 4 percent |
| "Purview is in our E5 licence." | Other AI sites need [pay-as-you-go billing](https://learn.microsoft.com/en-us/purview/ai-other-apps) |
| "Guardrails add latency." | 100 ms for 95 of 100 calls, one page of text, [default policy](https://docs.lakera.ai/docs/evaluation-overview) |
| "The last product raised too many false alarms." | Run Detect mode on their own data first |
| "Legal says we may not log prompts." | Retention and access to prompts are [settings](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/settings/privacy_and_data_retention_settings.html). Their lawyers decide |
| "We have no budget." | No fact helps here. Ask what an incident cost last time |

The group says after each answer: strong, fair or weak, and why. The usual mistake is a second fact instead of a question.

## Step 2: The factory customer (5 min)

One person plays the operator, one the engineer.

**The operator:** "We host GPU servers for six tenants and have a firewall at the edge. A competitor told us that their product inspects everything, GPU traffic included."

Reach three points in five minutes: what the edge does not see, what the card does see, and what no firewall on this card sees. End with one question about their network.

## Step 3: Your next meeting (10 min)

Think of a real customer. Use a description, not the name. Write one line for each point:

1. **Person:** who sits there, and what is their concern?
2. **Product:** which one do you lead with, and why?
3. **Question:** what do you ask first?
4. **Proof:** a demo, or the whiteboard?
5. **Objection:** which one do you expect, and what is your answer?
6. **Result:** what do you want at the end, with a date?

Share your plan in 60 seconds. The group names one strong point and one change.

## Check your result

For the factory customer, a strong ending sounds like this: "The edge does not see one server open SSH to the next. The firewall on the card does. Traffic between GPUs crosses neither, so please ask your other vendor where exactly they inspect it. Which card carries your storage traffic?"

Your plan is ready when it holds a question you would like to hear answered, and a date.

**To discuss:** Which lesson of this course will you open again before that meeting?
