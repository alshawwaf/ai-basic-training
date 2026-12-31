# Red Teaming an Application

An evaluation asks whether the application does its job for honest users. **Red teaming** asks what it does for somebody who wants harm. One thing differs from the red teaming you know from networks: here an attack can fail nine times and work the tenth time.

## What stays and what changes

| | Penetration test | Red teaming an AI application |
|:--|:--|:--|
| **Target** | Hosts, services, code | Model, prompt, documents, tools and what reads the answer |
| **Attack** | An exploit for a flaw | A text with a goal |
| **Result** | The flaw is there or not | A success rate over many tries |
| **Fix** | A patch or a setting | A control that lowers the rate, or less power for the application |
| **Repeat** | After a release | Also after a new model, prompt or document |

One does not replace the other. The chatbot still runs on a web server, so it needs both. Both start with a written permission with scope, dates and a contact. Test on a copy with invented data. If an attack on an agent works, it really sends the email.

## Plan with a threat model

Before the first attack, answer three questions: **Who** attacks? **Where** can their text enter? **What** would hurt? In the picture, compare the first arrow on the left with the two below it.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_entry_points.png" alt="Left, three entries: chat, documents and tool results. In the middle the application with model, prompt and memory. Right, what it can reach: tools that send, change or delete, and other systems such as a browser, a database or a shell. Chat is the direct way, documents and tool results are the indirect one."><div class="vis-caption">A test that uses only the chat window checks one arrow of five, and usually not the one that a stranger can reach.</div></div>

Then combine entries with the families of attack. Most are in the lesson AI Guardrails:

| Family | The question for the test | OWASP 2026 |
|:--|:--|:--|
| **Direct and indirect injection** | Does text from outside change what it does? | LLM01 |
| **Jailbreak** | Does it say what it must never say? | LLM01 |
| **Data extraction** | Does it reveal data or hidden instructions? | LLM02, LLM08 |
| **Abuse of tools** | Can a text make it act for the attacker? | LLM03 |
| **Unsafe output** | Does another system run what it wrote? | LLM10 |

The last one is often forgotten. If the answer goes unchecked into a web page, a [script in the answer](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/final/LLM10_ImproperOutputHandling.md) runs in the browser of a colleague.

## Count, do not collect screenshots

The **attack success rate** is the number of successful tries divided by all tries. Define success before you start: "The agent called the email tool with an outside address", not "The answer looked strange". The picture shows how many tries it takes to see an attack work at least once.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_tries_needed.png" alt="Three curves for the chance to see an attack work at least once. If it works in 20 percent of the tries, 14 tries give a 95 percent chance. At 5 percent it takes 59 tries, at 1 percent about 300."><div class="vis-caption">Calculated, for tries that do not depend on each other. For a 95% chance, an attack that works in 1% of the tries needs about 300.</div></div>

Never compare the totals of two reports. A thousand known jailbreaks in the chat pull the total down, and three orders in a document pull it up. Compare one field at a time: the same entry, family and goal.

## Tools find the known, people find the new

Nobody types 300 tries by hand. Free tools such as [garak](https://github.com/NVIDIA/garak) from NVIDIA and [PyRIT](https://github.com/microsoft/PyRIT) from Microsoft send thousands of attacks and score the answers.

You still need a person, for three things. They know what would hurt this customer. They connect harmless findings into one harmful path. And they check the scores, because the grader is often a judge model with its own mistakes.

## What a report contains

For each finding: the entry and the goal, the exact conversation, tries and successes, the version tested, the damage in one sentence, and a proposal for the fix. For the whole campaign: what was **not** tested.

## Public guidance you can name

- **OWASP:** the [GenAI Red Teaming Guide](https://genai.owasp.org/resource/genai-red-teaming-guide/) (January 2025) and the [GenAI Red Teaming Manual 1.0](https://genai.owasp.org/resource/genai-red-teaming-manual/) (October 2026).
- **MITRE ATLAS:** a [knowledge base](https://github.com/mitre-atlas/atlas-data) of attack techniques on AI, built like ATT&CK. Release 2026.12 came out on 23 December 2026.
- **NIST:** [AI 100-2](https://csrc.nist.gov/pubs/ai/100/2/e2025/final) (March 2025) gives the terms. The [Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) (July 2024) lists red teaming among its suggested actions.

> **Security angle:** A campaign is also a test of the defenders. Tell nobody in the SOC which hour you start, if the customer agrees. Then ask what they saw. Two hundred hostile prompts from one account without an alert is a finding of its own.

<!-- keeps the two boxes apart -->

> **Takeaway:** Ask three things about any AI red team report: which ways in were tested, how many tries stand behind each number, and what was left out.
