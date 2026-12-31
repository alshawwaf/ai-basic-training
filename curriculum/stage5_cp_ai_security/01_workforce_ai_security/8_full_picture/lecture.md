# The Full Picture

Follow one prompt from the keyboard to the event log and you can explain the whole product on a whiteboard. This matters in a customer meeting, because most hard questions are about this path: where do you look, who reads it, and what happens if you are not there?

## The path of one prompt

1. **Capture.** A user presses Enter. The browser extension, the desktop client or the firewall sees the prompt.
2. **Analyse.** The content goes to Check Point's cloud. Patterns and AI look for sensitive data, rate the risk and name the use case.
3. **Decide.** Access rules come first, then the rules for data and for agents. The result is one of the six actions.
4. **Record.** The event is logged with user, application, account, rule and action. It feeds the dashboard and, if you want, a SIEM.

The user waits during steps 1 to 3. The guide gives no figure for this delay, so measure it in the trial and do not quote one.

## Where the check can stand

The four places below see different things. This table answers most questions about coverage:

| Place | Sees | Needs |
|:--|:--|:--|
| **Browser extension** | AI web apps: prompts, paste, uploads | Windows, macOS or ChromeOS |
| **Desktop client** | Desktop apps, coding assistants, MCP servers | Enterprise package, Windows 10 or macOS 15 on Apple Silicon |
| **Security Gateway** | Prompts and files to seven chat services | R82.20, HTTPS Inspection, own licence |
| **Claude Inference Hooks** | Prompts in Claude Enterprise | Claude Enterprise plan |

Inference Hooks are a function of Claude Enterprise: Claude sends each prompt to a security service first and waits for allow or deny ([overview](https://platform.claude.com/docs/en/manage-claude/inference-hooks)).

The **Essentials** package covers web applications. **Enterprise** adds desktop apps, developer tools and MCP ([introduction](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/introduction/introduction_to_workforce_ai_security.html)).

The gateway part belongs to the Content Awareness blade and lists ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Claude, Grok and Perplexity ([R82.20 guide](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/genai/workforce_ai_security.html)). It needs no software on the laptop, but it sees only traffic that passes the gateway. For R82.10, ask Check Point first: its guides do not describe this function.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_check_places.png" alt="Five paths from the device through the network to the AI service. The browser extension and the desktop client check on the device, the Security Gateway in the network, and Inference Hooks at the AI service. The path of a private phone has no check."><div class="vis-caption">Where each check stands on the way to the AI service. A check on the device needs software there, and the gateway sees only what passes it. A private phone has neither.</div></div>

Other connections, such as the Claude Compliance API, Microsoft 365 Copilot and Cursor, give visibility. They do not stop a prompt.

## Three questions you should expect

**"Do you read our prompts?"** The analysis runs in the cloud, in one of seven regions such as the EU, the UK or the US. The customer decides how long data is stored and from which risk level. Role permissions control who may see a prompt.

**"What if your service is down?"** Ask what should happen, because it can be a setting. For Claude Inference Hooks the customer chooses between blocking and allowing the request. In content moderation rules the default is to allow. Test the other paths in the trial.

**"Is this the old GenAI Protect?"** Yes, it is the successor. Check Point stopped selling GenAI Protect in 2026 ([life cycle policy](https://www.checkpoint.com/support-services/support-life-cycle-policy/)). You still meet the old name in folder names and service addresses.

## What it does not cover

Workforce AI Security governs the AI that employees use. It does not protect a chatbot that the customer builds for its own clients; that is the job of AI Guardrails, the next lesson. Agents that work on their own follow in AI Agent Security + MCP. The hardware below all this was the topic of the stage AI Factories.

It also cannot see private devices, or people who read a screen and type the text elsewhere. Say so before the customer finds out. A clear limit makes the other claims easier to believe.

> **Security angle:** Test the gaps, not only the demo. In a trial, send the same invented customer record in four ways: typed, pasted, as a file and from a desktop app. Then try it with a private account. Five results on one page tell the customer more than any slide, and they show which package is needed.

<!-- -->

> **Takeaway:** Capture, analyse, decide, record. If you can say for each step where it runs and what it cannot see, you can answer nearly every question about the product.
