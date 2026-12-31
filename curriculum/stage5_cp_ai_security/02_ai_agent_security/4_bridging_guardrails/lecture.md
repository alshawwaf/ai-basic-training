# Bridging Agents & Guardrails

In the lesson AI Guardrails you attacked a model and watched the Guard API flag your prompts. In the last step you built an agent with two tools. Neither protects the other yet: your agent accepts any prompt. This step puts the check in front of the agent, with three nodes.

## Where the check goes

The Guard API does not sit in the traffic like a firewall. It gives an opinion when somebody asks. So your workflow has to ask, read the answer and act on it.

| Node                   | What it does                                          | If you leave it out                          |
|:-----------------------|:------------------------------------------------------|:---------------------------------------------|
| **HTTP Request**       | Sends the prompt to `https://api.lakera.ai/v2/guard`  | Nobody looks at the prompt                   |
| **IF**                 | Reads one field, `flagged`                            | The attack is logged and still runs          |
| **Respond to Webhook** | Tells the user that the prompt was blocked            | The caller waits for an answer               |

If `flagged` is `true`, the workflow ends there. The agent never starts, so it calls no tool and costs no model tokens. If it is `false`, the prompt goes on to the agent, which stays as you built it.

## What the answer looks like

For an attack, the answer is short. With `breakdown` set to `true`, it also lists each detector that ran.

```json
{
  "flagged": true,
  "breakdown": [
    {"detector_type": "prompt_attack", "detected": true, "result": "l1_confident"}
  ]
}
```

This example is shortened. Your workflow should decide on `flagged` alone, because the policy in the dashboard sets it. The breakdown is for people: for the log, and for the explanation to the user.

## Two ways to think you are protected

**The project is in Detect mode.** Then `flagged` is always `false`, even for an obvious attack. The [detection still appears](https://docs.lakera.ai/docs/projects) in the breakdown and in the dashboard, so the logs look good while every attack passes. Watch and tune in Detect mode, then switch to Enforce.

**The check fails and the workflow goes on.** A timeout or a wrong key gives you no field `flagged` at all. If your workflow treats "not true" as "clean", an outage opens the door. Let n8n stop on an error, or test for `flagged` being `false` before the agent may start. In firewall language: decide whether you fail open or fail closed.

## Who can stop it for you

In your n8n workflow, you enforce. On some platforms the platform or a gateway does it:

- **Microsoft Copilot Studio** checks each tool call inline and blocks a malicious one, after a [separate setup](https://docs.lakera.ai/docs/agent-security/connecting-platforms) for each environment.
- **Amazon Bedrock AgentCore** can ask AI Guardrails from a policy since December 2026. If the check cannot run, [the request is denied](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-third-party-guardrails.html).
- **A Check Point gateway** detects MCP traffic [from R82.10](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_SecurityManagement_AdminGuide/Security_Management/R82.20/creating_application_control_and_url_filtering_rules/mcp_detection_and_visibility.html), and a rule can accept or drop it. For MCP over HTTPS it needs HTTPS Inspection.

> **Security angle:** The scan at the entrance sees what the user types. It does not see the tool descriptions, the log lines or the tickets that the agent reads later. An attacker who cannot pass the front door sends a ticket instead. When a customer says "we already have guardrails", ask which texts go through them.

<!-- -->

> **Takeaway:** A guardrail answers a question. Your application must ask it, obey the answer, and refuse to go on when no answer comes.
