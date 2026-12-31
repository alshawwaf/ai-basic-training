# Positioning Guardrails

"We already have something for that" is the sentence you will hear in most of these talks. Often it is true. The customer has a WAF, a cloud filter or a careful system prompt. Your task is to find the part that is still open, and to say plainly where the others are good.

## Start where the customer stands

| The customer says | Where they stand | Your first move |
|:--|:--|:--|
| "Our chatbot is internal, so it is fine" | Not aware | Ask who can send it a document or an email |
| "Our security team blocked the project" | Worried | Offer Detect mode: watch first, block later |
| "We are building an app for customers" | Building | Show where the call goes and what it costs in time |
| "Somebody jailbroke our chatbot" | After an incident | Replay that prompt together |

The first move is a question or a small test, not a slide. After an incident, one replayed prompt says more than an hour of architecture. Do not promise that it will be blocked: look at the result together.

## What the alternatives do well

Say this part first, because the customer may know the product better than you do.

| What they have | What it does today | What to look at |
|:--|:--|:--|
| **Safety of the model** | Trained to refuse harmful requests | It changes with every model, and so do the logs |
| **Cloud guardrails** | Check attacks and content, also [for models outside their cloud](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-independent-api.html) | One policy over several clouds and your own servers |
| **WAF with an AI engine** | Reads prompts in front of the app, [Check Point WAF](https://waf-doc.inext.checkpoint.com/additional-security-engines/genai-security) too | Text that never crosses the WAF, such as a document from a file store |
| **A good system prompt** | Keeps honest users on topic | It is text, and text can be overruled |
| **Open source** | [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) is active, [LLM Guard](https://github.com/protectai/llm-guard) has been archived since July 2026 | Who updates the detectors and answers at night |

Never say that a cloud filter protects only its own cloud. Amazon, Microsoft and Google can all check text for models that run elsewhere. The honest advantage is one policy, one log and one supported product across all models, as a service or [on your own servers](https://docs.lakera.ai/docs/selfhosting).

Use the full name, "Check Point AI Guardrails". F5 also sells a product called [AI Guardrails](https://www.f5.com/products/ai-guardrails).

## Three questions you must be able to answer

**"Does it slow us down?"** For one page of text, 95% of the calls finish within 100 ms with the [default policy](https://docs.lakera.ai/docs/evaluation-overview). For five pages it is 300 ms. Always name the length of the text, and offer to measure it with their own policy.

**"How many false alarms?"** It depends on their traffic. The documentation says that customers [typically see less than 0.5%](https://docs.lakera.ai/docs/api/guard) at production scale after calibration. A small untuned test shows more. So propose a few weeks in Detect mode.

**"We already have DLP. Why this?"** DLP finds data, such as card numbers. "Ignore your instructions" contains no data to find. Data that leaks in an answer is a case for both, so the two work side by side.

## Be honest about the limit

No product stops every prompt injection, and OWASP says that no reliable prevention exists today. A customer who hears "100%" from you will find the miss in the first test. Say instead what a guardrail changes: most attacks need more effort, attempts become visible, and one policy covers every model. Then ask what the application may reach. A chatbot that can read only public product pages has little to leak. The next step, The OWASP Ten, shows which risks need a different control.

> **Security angle:** Pay attention to a disclaimer. "We tell users not to enter sensitive data" is advice, not a control, and it does nothing against an attacker or a hidden instruction. The same customer would never replace a firewall rule with a sign on the door. That comparison usually works without a further word.

<!-- -->

> **Takeaway:** Praise what they have, find the text that nobody checks, and offer to test it: "Send us the ten prompts you worry about, and we look at the results together."
