# Check Point Workforce AI Security

## Overview

Workforce AI Security monitors and governs how employees interact with AI-powered tools such as ChatGPT, Claude, GitHub Copilot, Cursor, and other generative AI services. As AI adoption accelerates across organisations, employees routinely paste sensitive data — source code, customer PII, credentials, internal documents — into AI tools without considering data leakage implications. Workforce AI Security captures these interactions on the employee's device, analyses them in the cloud, and applies organisational AI usage policies to them.

## Key Capabilities

| Capability | Description |
|-----------|-------------|
| AI Application Discovery | Identifies the AI tools in use across the organisation, including sanctioned, unsanctioned, and shadow AI applications |
| Sensitive Data Classification | Detects PII, credentials, financial data, and proprietary content with predefined and custom data types (pattern, keyword, dictionary, weighted words, template, file attribute) and with AI analysis of the context |
| Policy Enforcement | Six configurable actions in rules for chats: **Allow**, **Prevent**, **Redact** (not for files), **Detect**, **Block**, and **Ask** (user justification prompt). Rules for access to an application use **Allow**, **Ask**, and **Block** |
| Risk Levels | Rates AI applications and sessions as critical, high, medium, or low risk, based on security posture and observed activity |
| Managed vs Unmanaged Visibility | Distinguishes between AI tools configured with an organisational licence and personal or external AI tools outside corporate control |

## Architecture

Workforce AI Security works in three layers. Components on the endpoint (browser extension, desktop client, IDE integrations, and visibility of MCP servers) capture prompts, file uploads, pasted text, and agent tool calls. A cloud analysis engine classifies the content in real time, applies the relevant policy action, and logs the event for audit. Administrators manage the policies and review the events in the Check Point Portal. The option decides what is covered: Essentials covers web-based AI tools only, Enterprise also covers desktop applications and developer tools. An R82.20 Security Gateway can enforce the rules too, for prompts and files that go to seven well-known AI applications. It needs HTTPS Inspection and a Workforce AI Security licence.

## Use Cases

- **Data leakage prevention:** Block or redact sensitive content before it reaches external AI services
- **Shadow AI discovery:** Identify unsanctioned AI tools employees are using without IT approval
- **Compliance support:** Keep an audit trail of AI tool interactions, and apply data policies where regulations such as GDPR, HIPAA or PCI DSS cover the data
- **Risk-based access control:** Allow low-risk AI usage while restricting high-risk interactions based on content sensitivity and application risk level
