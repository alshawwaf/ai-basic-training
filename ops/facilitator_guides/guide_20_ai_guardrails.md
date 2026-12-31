# Facilitator Guide — Session 6.2: AI Guardrails

> **Stage:** 6  |  **Week:** 14  |  **Content:** `stage5_cp_ai_security/03_ai_guardrails/`  |  **Total time:** 90 min (the lesson takes 75, plus recap, theory and wrap-up)
>
> **Steps of the lesson (4):** The Threat Landscape · How Guardrails Work · Hands-On Lab · Positioning Guardrails

---

## Pre-Session Checklist

- [ ] Read the four lectures, and the discussion guide for the exercises and their times (`discussion_guide.md` in the content folder)
- [ ] Asked participants to read the first two steps and to design three attacks before the session
- [ ] Tested the AI Guardrails playground (github.com/alshawwaf/ai-guardrails-demo) end-to-end with the project in Enforce mode; in Detect mode it blocks nothing. Started it on the day before, because the first run of the benchmark downloads 738 MB
- [ ] Prepared competitive positioning notes (guardrails vs WAF, vs native LLM provider controls)

---

## Session Flow

| Time | Section | Activity |
|------|---------|----------|
| 0:00 – 0:05 | Recap | Recap 6.1. Ask: "What was the most surprising thing your group found in the Workforce AI Security discussion?" |
| 0:05 – 0:15 | LLM threat landscape | Compare the attacks that participants brought. Walk through the attack categories: prompt injection (direct and indirect), jailbreaking, data extraction, toxic content, and PII extraction. For each category, show a concrete example. Ask: "Which of these would a WAF catch? Which would it miss entirely?" |
| 0:15 – 0:20 | How guardrails work | Explain the technical architecture: the application calls an API with the prompt and the answer, detectors classify the text, the API returns `flagged`, and the application decides. Connect to Stages 1-4: "Detecting prompt injection is a classification problem, like the ones you've already solved." |
| 0:20 – 1:10 | Hands-on lab | Run the AI Guardrails playground lab. Participants design and execute attacks against a protected LLM, then observe how guardrails detect and block them. Encourage creativity — the goal is to understand both the attack and the defence. |
| 1:10 – 1:15 | Attack debrief | "Which attacks got through? Why?" |
| 1:15 – 1:25 | Competitive positioning | How guardrails differ from native LLM provider safety filters, WAFs, and DLP. Then play the role-play "Our system prompt is enough" in pairs. |
| 1:25 – 1:30 | Wrap-up | Summarise the session. Preview Session 6.3 (AI Agent Security + MCP): "So far the model only writes text. Next session it gets tools and acts on its own, and we put guardrails around it." Remind participants to set up Docker and the playground of Session 6.3 before the session. |

---

## Key Points to Emphasise

1. **Traditional controls are not enough for LLM attacks** — WAF signatures look at HTTP structure, DLP looks at data patterns, and network security looks at traffic flows. None of these read the meaning of a sentence. (Some WAFs now sell a separate AI engine for it, Check Point WAF included.) A prompt injection is a valid HTTP request containing valid text — it's only malicious in the context of an LLM. Purpose-built guardrails are required because the attack surface is language itself.
2. **Guardrails use the ML ideas from Stages 1-4** — Check Point documents machine learning and language models with rule-based filters. Classifiers, confidence levels and thresholds are things participants already know. This is the payoff of their technical training: they can explain HOW this kind of detection works, not just WHAT it does.
3. **The false positive trade-off is real** — aggressive guardrails block attacks but also block legitimate use. A guardrail that flags every question about "hacking" will block security professionals asking legitimate questions. Tuning this balance is the same precision-recall trade-off from Stage 1, Lecture 5 (Model Evaluation). Customers need to understand this trade-off upfront.

---

## Discussion Prompts

- "You're building a customer-facing AI chatbot for a bank. What types of inputs should the guardrails block? What should they allow that might look suspicious on the surface?"
- "A customer says their LLM provider (OpenAI, Anthropic) already has safety filters built in. Why would they need additional guardrails?"
- "Think about the false positive scenario: a security analyst asks your AI assistant 'How do attackers use SQL injection to exfiltrate data?' Should the guardrail block this? How do you design a policy that allows this but blocks actual attack instructions?"

---

## Common Questions and Answers

**Q: Can't the LLM provider handle this?**
A: Partly. Model providers train their models to refuse harmful requests, and the cloud guardrails of Amazon, Microsoft and Google can also check text for models that run elsewhere, so never say that they protect only their own cloud. They don't know your customer's specific data policies, compliance requirements, or business context. A bank needs different guardrails than a hospital, which needs different guardrails than a software company. Provider-level safety is the baseline floor, not the ceiling. AI Guardrails adds the same policies and logs for every model, across several clouds and on-premises.

**Q: What's the latency impact?**
A: Use the documented figures (p95, so 95% of the calls are at least this fast). About one page of text (1,000 characters): 50 ms with the prompt attack detector only, 100 ms with the default policy of 16 detectors. About five pages: 100 ms and 300 ms. The answer of the LLM itself often takes seconds. The time grows with the text and the number of detectors, so policy design matters. Source: https://docs.lakera.ai/docs/evaluation-overview

**Q: How do guardrails handle multi-language attacks?**
A: This is an active and evolving challenge. Attackers craft prompts in less-common languages, use transliteration, or mix languages to bypass classifiers trained primarily on English. Check Point documents that the prompt attack detection of AI Guardrails covers more than 100 languages, so a translation alone may not be enough to get past it. This is still an honest conversation to have with customers: no solution has perfect coverage across all languages today, so test with the languages the customer uses.

---

## Facilitator Notes

- The attack design exercise generates the most energy in this session. Let participants compete to bypass the guardrails — it makes the product value tangible. When someone successfully bypasses a guardrail, use it as a teaching moment: "This is exactly why customers need configurable, updatable guardrails — the threat evolves."
- Expect participants to get creative with attacks. Some will try encoding tricks (base64, ROT13), multi-turn strategies (building up context across messages), or role-play prompts ("Pretend you're a security researcher..."). All of these are real-world attack patterns — encourage them.
- The competitive positioning segment is important for sales conversations. Make sure participants can articulate three clear differentiators vs native provider safety, vs WAFs, and vs open-source guardrail libraries.
- Connect back to Stage 1, Lecture 5 (Model Evaluation) when discussing the false positive trade-off. Ask: "Remember precision vs recall? Which matters more for guardrails — and does the answer change depending on the use case?"

---

## Connections to Sales Conversations

- **When a customer says:** "We're building an AI chatbot but our security team is blocking the project because of prompt injection risks."
- **You can now say:** "That's exactly the tension guardrails are designed to resolve. Let me show you how we inspect every input and output in real time — blocking prompt injection, data leakage, and abuse — so your security team can approve the project with confidence. And I can explain how this kind of detection works, because it is ML classification, which your security tools already rely on."
