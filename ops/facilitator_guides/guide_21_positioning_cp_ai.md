# Facilitator Guide — Session 6.4: Positioning Check Point AI Security

> **Stage:** 6  |  **Week:** 15  |  **Content:** `stage5_cp_ai_security/04_positioning_cp_ai/`  |  **Total time:** 60 min
>
> **Steps of the lesson (4):** Four Customer Concerns · Competitive Positioning · Building Your Demo · Role-Play Scenarios

---

## Pre-Session Checklist

- [ ] Read the four lectures, and the discussion guide for the exercises and their times (`discussion_guide.md` in the content folder)
- [ ] Asked participants to prepare their pitch, and to read the fact table of the exercise "The All-Microsoft Customer"
- [ ] Prepared the briefs for the all-Microsoft customer, the hot seat and the factory customer (printed or screen-shared)
- [ ] Planned the program wrap-up celebration — acknowledge graduates, connect to capstone deliverables

---

## Session Flow

| Time | Section | Activity |
|------|---------|----------|
| 0:00 – 0:05 | Recap | Recap 6.3. Ask: "What was the most dangerous agent threat you identified in the lab — and how would you explain it to a customer?" |
| 0:05 – 0:15 | Unified pitch delivery | Start from the four customer concerns. Employees: Workforce AI Security (visibility + control). Own applications: AI Guardrails (LLM protection). Agents: AI Agent Security (agent discovery, risk rating and runtime checks). Own GPU servers: the AI Factory Firewall from Stage 5, an infrastructure product next to the three AI Security products. Demonstrate a 2-minute unified pitch. Ask: "What would you change for your top account?" |
| 0:15 – 0:35 | Competitive positioning | Cover head-to-head positioning against key competitors and open-source alternatives, then play "The All-Microsoft Customer" in pairs. For each competitor, identify: what they do well, where Check Point differentiates, and the question to ask the customer. The large vendors now cover employees, applications and agents too, so nobody should say that a competitor has nothing in an area. Lakera is part of Check Point, not a competitor. |
| 0:35 – 0:50 | Role-play scenarios | Run the hot seat (10 min): one person answers objections, 60 seconds each. Then the factory customer (5 min): one participant plays the SE, another the operator of GPU servers. Rest of group observes and debriefs. |
| 0:50 – 1:00 | Next meeting + program wrap-up | Each participant names one real customer, the product to lead with and a date. Then celebrate the full AI Ninja Program completion. Recap the journey: from "What is ML?" to building a RAG assistant, to the AI factory, to positioning AI security. Connect to capstone: graduates now demo BOTH their RAG assistant AND Check Point AI Security. |

---

## Key Points to Emphasise

1. **Lead with customer concern, not product name** — never open with "Let me tell you about Workforce AI Security." Open with the customer's pain: "Your employees are already using AI tools — do you know which ones?" The product is the answer to a question the customer is already asking.
2. **The Ninja knowledge IS the differentiator** — every competitor has a product datasheet. What participants have that competitors' SEs don't is the ability to explain WHY the technology works: what models detect prompt injection, how classification catches sensitive data, why traditional security misses LLM attacks. Technical depth builds trust.
3. **Demo over deck** — a 5-minute live demo of Workforce AI Security discovering shadow AI tools, or guardrails blocking a prompt injection in real time, is worth more than 30 slides. Always push to show, not tell. The hands-on lab experience from Sessions 6.2 and 6.3 prepares participants to run these demos confidently.

---

## Discussion Prompts

- "You have 2 minutes with a CISO in an elevator. They say 'We're not worried about AI security yet.' What do you say?"
- "A customer is evaluating three AI security vendors. They ask: 'Why Check Point?' Give your answer — then the group will critique it."
- "Think about your top account. Which of the four concerns (employees, own applications, agents, own GPU servers) would you lead with — and why?"

---

## Common Questions and Answers

**Q: What if the customer hasn't started with AI yet?**
A: They have — they just don't know it. Employees are using ChatGPT, Copilot, Gemini, and other AI tools through browsers and personal accounts. The discovery capability in Workforce AI Security shows it. Position the first conversation as an assessment: "Let us show you what's already happening in your environment." The data always tells a compelling story.

**Q: How do I handle a customer who only wants one product (e.g., just guardrails)?**
A: Start where the pain is. If they only need guardrails today, sell guardrails today. But during the engagement, ask: "Who in your organisation is using AI tools beyond this application?" and "Are any of your teams building AI agents?" These discovery questions naturally expand the conversation to the full platform. Land and expand is the right motion — never force a customer into a bundle they don't need yet.

**Q: How do I position against free open-source tools?**
A: Open-source guardrail libraries (Guardrails AI, NeMo Guardrails, LLM Guard) are building blocks, not solutions. They require engineering effort to deploy, maintain, and update. LLM Guard was archived in July 2026 and is no longer maintained. NVIDIA's NeMo Guardrails is still active, but NVIDIA's enterprise support for the packaged microservice ended on 1 October 2026. The positioning is the same as Linux vs enterprise Linux, or OpenSSL vs a managed TLS service: the technology might be similar, but the operational overhead and enterprise readiness are the differentiators. Ask: "Who on your team will maintain and update the open-source guardrails when new attack techniques emerge next month?"

---

## Facilitator Notes

- This is the final session of the entire AI Ninja Program. End with energy. The role-plays should feel like a graduation exercise, not a test. Encourage participants to be creative and challenge each other.
- During role-plays, watch for participants who default to feature-listing instead of leading with pain. Gently redirect: "You started with the product. Try again — start with the customer's problem."
- The program wrap-up should be celebratory. Acknowledge the journey: 15 weeks, from foundational ML to building AI applications to positioning AI security. Participants have a rare combination of technical depth and sales acumen.
- Connect to the capstone explicitly: graduates will demo both their Stage 4 RAG assistant (showing they can build AI) and Check Point AI Security (showing they can secure AI). This dual capability is what makes them AI Ninjas.
- If time permits, ask each participant to share their single biggest takeaway from the entire program. This creates closure and reinforces the learning.

---

## Connections to Sales Conversations

- **When a customer says:** "We need AI security but we're not sure where to start."
- **You can now say:** "Let's start with visibility. We'll run a quick assessment to see which AI tools are already in your environment — most organisations are surprised by the results. From there, we'll map your AI initiatives — chatbots, copilots, agents — and build a security strategy that matches. I can walk you through exactly how the technology works under the hood, so your team understands what they're buying."
