# Facilitator Guide — Session 6.1: Workforce AI Security

> **Stage:** 6  |  **Week:** 14  |  **Content:** `stage5_cp_ai_security/01_workforce_ai_security/`  |  **Total time:** 60 min
>
> **Steps of the lesson (8):** The Shadow AI Problem · Data at Risk · The Six Policy Actions · Policy Matrix Builder · Redaction in Action · Dashboard Deep Dive · Risk Scoring · The Full Picture

---

## Pre-Session Checklist

- [ ] Read the eight lectures, and the discussion guide for the exercises and their times (`discussion_guide.md` in the content folder)
- [ ] Prepared a live demo environment for the Workforce AI Security dashboard (or screenshots as backup)
- [ ] Familiarised yourself with the 6 policy actions and can explain each without notes

---

## Session Flow

| Time | Section | Activity |
|------|---------|----------|
| 0:00 – 0:05 | Recap | Recap Stage 5 (AI Factories). Ask: "What does the firewall on the network card see, and what does it not judge?" (Connections between servers; not the meaning of a prompt.) Bridge: "Now we look at the people who type the prompts." |
| 0:05 – 0:15 | AI security challenge | Introduce the problem: employees are adopting AI tools faster than security teams can track. Frame the question: "What happens when you block AI entirely vs allow it with no controls?" |
| 0:15 – 0:30 | Dashboard walkthrough | Live demo of the Workforce AI Security dashboard. Walk through: discovered apps, user activity, sensitive data events. Ask: "What would your CISO want to see first?" |
| 0:30 – 0:40 | Policy design deep dive | Cover the 6 policy actions in detail. For each action, ask: "When would you use this instead of the others?" Emphasise that the goal is enablement, not blocking. |
| 0:40 – 0:55 | Discussion exercises | Do the policy matrix together. If the group has read the steps before, add the role-play on patient data. The other exercises are homework, because all six take 85 minutes. Focus on real-world scenarios participants encounter in their accounts. |
| 0:55 – 1:00 | Wrap-up | Summarise the session. Preview Session 6.2 (AI Guardrails): "Now that we've covered the people who use AI tools, next we protect the AI applications a company builds itself." Ask participants to read the first two steps of AI Guardrails and to design three attacks. |

---

## Key Points to Emphasise

1. **Blocking AI can create shadow AI** — when security teams ban AI tools outright, employees often find workarounds (personal devices, browser extensions, copy-paste to personal accounts). The risk doesn't disappear; it becomes invisible. Managed access is always safer than blanket prohibition.
2. **Sensitive data classification is ML in production** — the detection of PII, source code, and financial data in AI prompts is a classification problem, like the ones participants solved in Stage 1. Part of it uses pattern rules, keywords and dictionaries. Context data types use AI to judge the meaning of the text. This is a concrete example of ML they already understand.
3. **Managed vs unmanaged is the critical metric** — the most important number on the dashboard isn't "how many AI tools are in use" but "how many are managed vs unmanaged." An organisation with 50 managed AI tools has better security posture than one with 5 unmanaged tools.

---

## Discussion Prompts

- "If you ran the discovery scan on your largest customer's environment right now, how many AI tools do you think it would find? What would surprise the CISO most?"
- "A customer says they've solved this by putting AI tools on an allow-list. What gaps does that approach leave?"
- "How would you design different policies for the engineering team vs the finance team vs the executive team?"

---

## Common Questions and Answers

**Q: How is this different from DLP?**
A: Be honest: its data rules are DLP rules too. The difference is what comes with them: discovery of AI apps and agents, the difference between managed and unmanaged accounts, rules for MCP servers and tools, and checks on prompts and pasted text while the user types. The policy can depend on the AI tool, the user and the type of data.

**Q: What if the customer has no AI tools in their environment?**
A: They almost certainly do — they just don't know it. The discovery capability is the opening move. Run an assessment and the results will speak for themselves. The average organisation runs ten AI applications a month, many of them without formal approval (Check Point AI Security Report 2026).

**Q: Can this see encrypted AI traffic?**
A: Yes. With the browser extension or the desktop client, the check happens on the device, where the user works with the AI tool. A Security Gateway can do the check too, from R82.20, but then it needs HTTPS Inspection.

---

## Facilitator Notes

- This is the first session of Stage 6, the last stage of the course. Participants have built AI (Stage 4) and seen where it runs (Stage 5). Now they secure its use. Make the bridge explicit: "You now know how these systems work under the hood — that's what makes you credible when selling security for them."
- The dashboard demo creates the most impact. If you can show a live environment with real discovered apps and data events, it will land far better than slides. Prepare a backup set of screenshots in case the demo environment is unavailable.
- Watch for participants who dismiss this as "just another CASB." The key points are prompt inspection, different rules for managed and unmanaged accounts, and rules for MCP servers and tools.

---

## Connections to Sales Conversations

- **When a customer says:** "Our employees are using AI tools everywhere and we have no visibility."
- **You can now say:** "That's exactly the problem Workforce AI Security solves. Let me show you what discovery reveals — the average organisation runs ten AI applications a month, many of them without formal approval. From there, we build policies that let your teams use AI productively while keeping sensitive data under control."
