# The Shadow AI Problem

A sales manager pastes a customer contract into a chatbot to get a summary. No malware ran, no port was scanned, and the security team never hears of it. This is shadow AI: people use AI tools for work that the company has not approved or does not know about. You cannot write a policy for tools you cannot see, so discovery comes first.

## How common shadow AI is

Three sources from 2026 give you the size of the problem:

- The average organisation runs **ten AI applications a month**, many without formal approval ([Check Point AI Security Report 2026](https://blog.checkpoint.com/ai-security/ai-security-threats-in-2026-insights-from-check-point-research/)).
- **4% of prompts are high risk**, about 1 in 25. A year earlier it was 2% (same report).
- In the UK, **31% of the people who use generative AI at work** do so without their employer knowing ([Deloitte, survey of May and June 2026](https://www.deloitte.com/uk/en/issues/generative-ai/genai-workforce-survey-shadow-ai.html)).

You may also meet the figure "1 in 17" from the first report. It belongs to one sector, business services, and is not the average. In May 2026 that sector had reached about 1 in 14.

## Why the account matters as much as the tool

Two people open ChatGPT. One signs in with the company's Enterprise workspace, the other with a private account. The address in the firewall log is the same, but the risk is not.

Workforce AI Security calls the first case **managed**: the organisation has a licence for the application. The second case is **unmanaged**: a personal or external tool that the company does not control. OpenAI, for example, uses personal chats to train its models unless the user turns that off. By default it does not use content from Business, Enterprise and Edu workspaces ([data controls FAQ](https://help.openai.com/en/articles/7730893-data-controls-faq)).

So a list of tools is only half an answer. A useful inventory names the tool, the kind of account and the people behind it.

## Where discovery looks

A firewall log shows domains. Discovery has to look closer to the user, in four places:

| Source | What it finds |
|:--|:--|
| **Browser extension** | AI web applications, with the account and the action |
| **Desktop client** | Desktop AI apps, coding assistants and MCP servers |
| **Endpoint scan** | Installed AI apps and agents, read-only |
| **SaaS connections** | Agents that run on platforms such as Microsoft Copilot Studio |

The endpoint scan is called Agentic Endpoint Discovery. It gives a quick first inventory and collects no usage data, so it suits the days before the client is rolled out. The extension and the client then show what people do ([administration guide](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security_Admin_Guide.pdf)). MCP servers connect an AI tool to other systems. The lesson AI Agent Security + MCP covers them.

## What a block at the firewall leaves open

A rule that blocks one chatbot domain stops that domain on your network. It does not reach a phone on mobile data, an AI feature inside an approved application, or a tool that nobody has listed yet.

Blocking is also common already. In the year to October 2025, 90% of organisations blocked some AI apps, yet 47% of AI users at work still used personal ones ([Netskope, 2026](https://threatlabs.netskope.com/reports/2026/cloud-and-threat-report-2026), a competitor's data). The share was 78% a year earlier. More company accounts, not only more blocking, went with the drop.

Discovery has limits too. It sees the devices where the extension or the client is installed. A private phone stays out of view, and you should tell the customer so.

> **Security angle:** An unknown tool can also be hostile. In December 2025 researchers found two Chrome extensions, with about 900,000 users together, that copied ChatGPT and DeepSeek chats and sent them to the attacker every 30 minutes ([OX Security](https://www.ox.security/blog/malicious-chrome-extensions-steal-chatgpt-deepseek-conversations)). In a proxy log, look for small uploads at a fixed interval to a domain that nobody knows.

<!-- -->

> **Takeaway:** Ask three questions about every AI tool: who uses it, with which account, and what goes in. Without those answers a customer is blocking by guesswork.
