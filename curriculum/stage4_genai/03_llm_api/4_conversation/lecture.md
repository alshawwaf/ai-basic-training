# Multi-Turn Conversation

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_conversation.py](solution_conversation.py).

---

## What you will learn

- How multi-turn conversation works in the chat API
- How to maintain conversation history across calls
- How context accumulates and affects later responses
- How to build a simple interactive security assistant

---

## Concept: Stateless API, stateful conversation

The API calls in this lesson are **stateless**: the provider has no memory of previous calls, and every call is independent. To create a conversation, you must pass the full history every time:

**Turn 1:**

```python
messages = [{"role": "user", "content": "What is lateral movement?"}]
reply1 = client.chat(system="You are a SOC analyst.", messages=messages, max_tokens=600)
messages.append({"role": "assistant", "content": reply1})
```

**Turn 2 — the model sees the entire history:**

```python
messages.append({"role": "user", "content": "How do I detect it?"})
reply2 = client.chat(system="You are a SOC analyst.", messages=messages, max_tokens=600)

# reply2 is informed by the lateral movement context from turn 1
```

This is why the conversation list grows with each turn. You are sending the entire conversation to the model every time, and you pay for all of it as input every time.

**Conversation state — `messages` grows on every turn**

| Turn | Length of `messages` you send | Last entry added                                                                   |
|:----:|:-----------------------------:|:-----------------------------------------------------------------------------------|
|  1   |               1               | `{user: "What is lateral movement?"}`                                              |
|  2   |               3               | `{user: "How do I detect it?"}` (after appending the assistant reply from turn 1)  |
|  3   |               5               | `{user: "Show me a Sigma rule"}` (after appending the assistant reply from turn 2) |
|  N   |           `2N − 1`            | the latest user question                                                           |

Every call ships the *entire* history because the API itself is stateless. The list keeps growing until you eventually hit the model's context window — at which point you must summarise older turns or drop them.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_conversation_growth.png" alt="Two side-by-side panels. Left bar chart titled 'Conversation length grows linearly (2N − 1 messages on turn N)' shows five cyan bars rising linearly: turn 1 with 1 message, turn 2 with 3, turn 3 with 5, turn 4 with 7, turn 5 with 9. Right panel titled 'Incident investigation — context builds' shows three rows. Each row has a grey 'turn' box on the left containing new evidence, an arrow, and a green box on the right showing what the model can now reason about. Turn 1: 'WORKSTATION-042 unusual outbound' → 'traffic anomaly, no attribution'. Turn 2: '+ winword.exe starts powershell.exe' → 'malicious document, probably from phishing'. Turn 3: '+ connected to 185.219.47.33:443' → 'phishing → execution → download or C2'.">
  <div class="vis-caption">Left: how the messages list grows on every turn — by turn 5 you're shipping 9 messages every call. Right: how that growing list lets the model reason over an entire investigation. Each turn doesn't replace the picture, it extends it.</div>
</div>

Some vendors also offer APIs that store the conversation for you, such as OpenAI's [Conversations API](https://developers.openai.com/api/docs/guides/conversation-state) and Google's [Interactions API](https://aistudio.google.com/docs/interactions). `llm_client.py` does not use them, so the history stays in your code.

---

## Concept: Context window limits

Every model has a maximum context window, measured in tokens. These are the models that `llm_client.py` uses:

- Claude Sonnet 4.6: 1,000,000 tokens
- GPT-6 Luna: 1,050,000 tokens
- Gemini 3.5 Flash-Lite: 1,048,576 tokens
- Local models with Ollama: often only 4,000 to 32,000 tokens

Limits change with each model release, so check the provider's own list:

- [Claude models](https://platform.claude.com/docs/en/models/overview)
- [OpenAI models](https://developers.openai.com/api/docs/models)
- [Gemini models](https://aistudio.google.com/docs/models)

What happens when a conversation outgrows the window depends on the provider. The Claude API [returns an error](https://platform.claude.com/docs/en/build-with-claude/context-windows). Ollama drops the oldest messages and carries on, and its [default window](https://docs.ollama.com/context-length) is only about 4,000 tokens on a machine with less than 24 GB of video memory. For long conversations, you need a **summarisation strategy**:

- Summarise earlier turns into a compact paragraph
- Drop old turns once the window is 80% full
- Use a vector store for long-term memory (the RAG approach)

---

## Concept: The incident investigation flow

An outline of a security investigation conversation. The lines in brackets say what you want from the model, they are not a recorded run:

```text
User: "We've detected unusual outbound traffic. The source is WORKSTATION-042."
Model: [describes likely scenarios]

User: "Logs show powershell.exe spawned by winword.exe with encoded commands."
Model: [narrows to a malicious document that runs PowerShell, probably delivered by phishing]

User: "The endpoint also connected to 185.219.47.33 on port 443."
Model: [assesses possible C2 communication, recommends isolation and threat hunting]
```

Each turn adds context. The model's later responses are informed by the full incident picture.

**Incident investigation — context builds progressively**

| Turn | New evidence the user shares                      | What the model can now reason about                                       |
|-----:|:--------------------------------------------------|:--------------------------------------------------------------------------|
|    1 | `"unusual outbound traffic from WORKSTATION-042"` | a traffic anomaly with no attribution                                     |
|    2 | + `"powershell.exe spawned by winword.exe"`       | a malicious document that runs PowerShell, probably delivered by phishing |
|    3 | + `"connected to 185.219.47.33:443"`              | the likely chain so far: phishing → execution → payload download or C2    |

Each turn doesn't *replace* the picture — it *extends* it. Because the previous turns are still in `messages`, the model's turn-3 answer is informed by everything from turns 1 and 2.

---

## What each task asks you to do

### Task 1: Two-turn conversation

Ask a security question, get a response, then ask a follow-up that refers to the first answer. Show that the model maintains context.

### Task 2: Incident investigation chain

Simulate a 3-turn incident investigation. Add context progressively (each turn reveals more about the incident).

### Task 3: Print conversation history

After the investigation, print the full conversation history in a readable format.

### Task 4: Interactive mode (bonus)

Build a simple `while True` input loop that lets you type questions. Maintain the conversation history. Exit on "quit".

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
