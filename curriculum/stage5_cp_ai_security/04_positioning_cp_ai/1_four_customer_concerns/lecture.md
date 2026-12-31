# Four Customer Concerns

A customer says "we need to do something about AI security", and you have about a minute before you name a product. Which one? Listen for the place the worry comes from. There are four such places, and each one leads to a different first sentence.

## Listen for the place, not the word

"AI" is in every sentence and tells you nothing. The place tells you who is at risk: the employees, an application, an agent, or the servers below them.

| What you hear | Lead with | Your opening |
|:--|:--|:--|
| "Employees use AI and we see nothing" | **Workforce AI Security** | "Let me show you which tools are in use, with which accounts, and what data goes in" |
| "We build an AI app and must secure it" | **AI Guardrails** | "Prompt injection comes in through the input. Let me show you one" |
| "Agents will do SOC work on their own" | **AI Agent Security** | "What is the worst it could do if somebody else gave it orders?" |
| "We run our own GPU servers" | **AI Factory Firewall** | "Which control sees traffic from one server to the next?" |

The second opening rests on a public list. OWASP puts [prompt injection first](https://genai.owasp.org/top-10-for-llm-applications-2026/) among the risks for LLM applications in 2026, so you do not have to argue that the problem is real.

If you hear two concerns, take the one with a date. A chatbot that goes live in March beats a worry without a deadline. If you hear none, ask: "Where does AI touch your data today?"

## Why the fourth one stands apart

The first three rows are the three AI Security products. They look at what people, applications and agents say to a model, and at what comes back.

The AI Factory Firewall is an infrastructure product next to them. It is a Check Point Security Gateway in a container, and it runs on the network card of a GPU server. It sees connections: who opens SSH to the neighbour, who pulls a model, which server talks to an unknown address. It does not judge the meaning of a prompt, and traffic between GPUs never crosses the card.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_words_connections.png" alt="Above, employees, an AI app and agents talk to models; Workforce AI Security, AI Guardrails and AI Agent Security stand in between. Below, two GPU servers, each with the AI Factory Firewall on its network card. It sees SSH and model pulls between the servers, but not the traffic from GPU to GPU."><div class="vis-caption">Four products, two kinds of view. The three above judge the text. The one below sees connections, and only those that cross the network card.</div></div>

So one customer can need two answers. "We run our own model on our own GPUs. Can someone trick it with a prompt?" sounds like the factory, but the worry is the text. That is AI Guardrails, which can also run in the customer's own data centre. The firewall on the card protects the servers around it.

## The pitch, when the question is broad

Sometimes the customer asks for the whole story. Two minutes are enough, in this order:

| Part | Time | What it has to do |
|:--|--:|:--|
| Landscape | 20 s | Name the places where AI arrives |
| Risk | 30 s | One concrete risk for each |
| Solution | 30 s | One product for each, one line long |
| Difference | 20 s | Any model, cloud or own data centre, and people who can explain it |
| Proof | 20 s | "Let me show you", and one demo |

Notice what is missing: the history of the company, a list of features, and the word "platform". If two minutes are too long, drop the landscape. The customer lives in it. Never drop the proof, because it is the only part that leads to a next step.

## When they say "we do not use AI"

They probably do. In Check Point's [AI Security Report 2026](https://research.checkpoint.com/2026/ai-security-report-2026/) the average organisation ran ten AI applications in a month. Do not contradict the customer. Offer a look: Workforce AI Security in Detect mode records what people use and blocks nothing. After some weeks the list of tools speaks for itself.

> **Security angle:** The place also names the evidence to ask for. Employees: a list of AI tools by account type. An app: the log of flagged prompts. An agent: its tools and what each may change. A GPU server: the log line for SSH to its neighbour. Where the customer has no evidence, you have found the project.

<!-- -->

> **Takeaway:** Hear the concern first and name the product second. Three products watch what is said to AI; the AI Factory Firewall watches the servers it runs on.
