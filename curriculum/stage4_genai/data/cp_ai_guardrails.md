# Check Point AI Guardrails

## Overview

AI Guardrails defends LLM-powered applications against prompt injection, jailbreaks, sensitive data extraction, and toxic or harmful content generation. As organisations deploy customer-facing chatbots, internal knowledge assistants, and AI-powered workflows, the LLMs behind these applications become attack targets. AI Guardrails provides a real-time scanning layer that inspects both inbound prompts and outbound responses to enforce application-level security policies. It comes from Lakera, which Check Point acquired in 2025, and is also the runtime layer of AI Agent Security.

## Architecture

AI Guardrails operates as a bidirectional inspection layer integrated into the LLM application pipeline:

- **Inbound scanning (user to LLM):** Analyses user prompts and reference documents, detecting prompt injection attempts, jailbreak patterns, and requests designed to extract system prompts or sensitive data
- **Outbound scanning (LLM to user):** Inspects model responses before delivery, catching sensitive data leakage, toxic content, policy violations, and unknown links that could lead to phishing sites

This dual-direction architecture ensures that both the input and output of the LLM are subject to security controls. One call, made before the answer is returned, can screen both. Check Point states a latency below 50 milliseconds; the real time depends on the length of the content and on the detectors that run.

## Detection Methods

| Method | Description |
|--------|-------------|
| Pattern Matching | Rule-based filters in the managed guardrails, and pattern rules in custom guardrails for structured formats such as national identifiers or ticket numbers |
| ML Classification | Machine learning and language models in the managed guardrails, updated daily against new attacks, with threshold levels from L1 (lenient) to L4 (paranoid) |
| Semantic Analysis | Semantic rules in custom guardrails that judge meaning rather than fixed phrases, so they catch paraphrases and work across languages |
| Contextual Analysis | Earlier messages are passed as context while the last interaction is screened; the Dangerous Deviation detector (beta) flags a dangerous tool call that neither the user nor the system prompt asked for |

## Threat Categories

- **Prompt injection:** Attacker-crafted input that overrides the application's system prompt or instructions
- **Jailbreaks:** Techniques that bypass the model's safety alignment to produce restricted content
- **Data extraction:** Prompts designed to leak the system prompt, personal data, or retrieval-augmented context
- **Toxic content generation:** Manipulation of the model into producing harmful or offensive output (crime, hate, profanity, sexual content, violence, weapons, self-harm)

## Deployment

AI Guardrails integrates via API into existing LLM application architectures — no changes to the underlying model are required. The application or an AI gateway calls the [Guard API (docs.lakera.ai)](https://docs.lakera.ai/docs/api/guard) for each interaction and acts on the result. It works with any model and runs as a cloud service (SaaS) or self-hosted.

On R82.20 a Check Point gateway can make the call instead of the application. The Threat Prevention blade AI Agent Security checks the text prompts that an application sends to a cloud model and blocks prompt injection. It needs HTTPS Inspection and an AI Guardrails licence.
