# The OWASP Ten

"We bought a guardrail, so the OWASP Top 10 is done." You will hear this sentence, and it is wrong in a useful way. Prompt injection is one risk of ten. This lecture shows where a guardrail stands among the ten.

## Which list is current

The [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) appeared in August 2026. Since the list of 2025, the numbers have moved. The order comes from a vote of the community and from 6,639 sorted incidents. The vote counts for three quarters, the incidents for one ([preface](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/final/LLM00_Preface.md)).

Look at the steep lines below. Excessive Agency climbed, Improper Output Handling fell.

<div class="lecture-visual"><img src="/static/lecture_assets/owasp_moves.png" alt="The ten risks of 2026 in order, each with a line from its place in the list before. Steep lines: Improper Output Handling fell five places to 10, Unbounded Consumption rose four to 6, Excessive Agency rose three to 3, Misinformation rose two to 7. Prompt Injection and Sensitive Information Disclosure stayed at 1 and 2."><div class="vis-caption">Only two risks kept their place. A number alone can mean another risk in an older document, so always add the name and the year.</div></div>

## The ten, with an example each

| 2026 | What it is | Example from security work |
|:--|:--|:--|
| **1 Prompt Injection** | Text changes what the model does | A phishing mail tells the SOC assistant to rate it harmless |
| **2 Sensitive Information Disclosure** | Data reaches somebody without the right to it | A help desk bot quotes a password from an old ticket |
| **3 Excessive Agency** | The model can do more than its task needs | A bot that reads rules can also delete them |
| **4 Supply Chain** | A model, package or data set from outside is bad | A model file runs code when it is loaded |
| **5 Data and Model Poisoning** | Somebody changed what the model learns or looks up | Planted samples teach it to pass one malware family |
| **6 Unbounded Consumption** | Nobody limits how much it computes | A stolen key runs up a bill over a weekend |
| **7 Misinformation** | A wrong answer sounds right and is acted on | An invented CVE number sends a team to the wrong server |
| **8 Hidden Context Exposure** | The hidden instructions leak and help an attacker | The system prompt holds a password |
| **9 Vector and Embedding Weaknesses** | The search returns the wrong text | Two customers share one index |
| **10 Improper Output Handling** | The application trusts what the model wrote | A script tag in an answer runs in the browser |

## What a guardrail sees, and what it does not

A guardrail reads text on its way in and out. That one fact sorts the list.

- **Its main job:** number 1, and even there OWASP knows no complete protection.
- **It helps in part:** 2, 3, 5, 8 and 10. It finds a card number, a strange tool call, an order in a planted document, a question about the prompt, an unknown link. It cannot tell who may see a file.
- **It does not touch:** 4, 6, 7 and 9. A bad model file does its damage before the first prompt. A false sentence, a stolen quota and the incident of another customer are all clean text.

<div class="lecture-visual"><img src="/static/lecture_assets/owasp_places.png" alt="An application drawn from left to right: before the start, the question and documents, the model, the answer, and the tools. Numbers show where each risk strikes. A guardrail stands before and after the model. Numbers 4 and 5 stand before the start, 1, 2, 8 and 9 on the way in, 6 and 7 at the model, 10 at the answer, 3 at the tools."><div class="vis-caption">Where each risk strikes. The two upright bars are the guardrail. Some risks pass both as clean text.</div></div>

## The control that carries each risk

| Kind of control | Main control for | Where this course covers it |
|:--|:--|:--|
| **Check at run time** | 1 | This lesson |
| **Rights and approval** | 2, 3, 9 | Workforce AI Security, AI Agent Security + MCP, Retrieval-Augmented Generation |
| **Design of the application** | 7, 8, 10 | Testing and Red Teaming AI, Tool Calling and Agents |
| **Supply chain** | 4, 5 | The step "Can You Trust This Model?" in HuggingFace Pre-trained Models |
| **Limits on use and cost** | 6 | The stage AI Factories |

This sorting is ours, taken from the measures OWASP lists. Most risks need more than one control. What a customer must prove is the subject of AI Governance and Law.

Check Point publishes [its own mapping](https://docs.lakera.ai/docs/agent-security/framework-mapping), with a column for what stays with the customer. In December 2026 it still used the numbers of 2025, and it is more generous than this page.

OWASP has a second list for agents, the [Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/). As soon as the model can act, use both. The lesson AI Agent Security + MCP works with the second one.

> **Security angle:** Use the list as an agenda, not as a scorecard. Ask the customer to write one name behind each number: who owns it today? Supply Chain and Unbounded Consumption easily stay empty when everybody thinks of the prompt first.

<!-- -->

> **Takeaway:** A guardrail has one main job on the OWASP list and helps with five more risks. The other four need clean suppliers, limits, tested answers and rights in the search.
