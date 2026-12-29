# Your First LLM API Call

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_first_api_call.py](solution_first_api_call.py).

---

## What you will learn

- The structure of an LLM API request: system, messages, max_tokens
- How to read and print the response
- How token limits affect response length
- The difference between a completion model and a chat model

---

## Concept: The chat API structure

An older **completion** model takes one piece of text and continues it. A **chat** model takes a list of messages with roles and writes the next one, as the assistant. All four providers in this lesson offer chat models, and their APIs share the same basic structure:

```python
response = client.chat(
    system="You are a helpful assistant.",          # sets the model's role/persona
    messages=[
        {"role": "user", "content": "Hello!"}       # the conversation so far
    ],
    max_tokens=200,                                  # hard cap on response length
)

# response is a string: the model's reply
```

Three parameters control every call:

- **`system`**: Sets who the model is and how it should behave. Not visible to the user.
- **`messages`**: The conversation history — list of `{"role": ..., "content": ...}` dicts.
- **`max_tokens`**: Hard upper limit on output tokens. 100 tokens is about 55 to 80 English words, depending on the model. You pay for the tokens the model writes, not for the limit.

**Anatomy of a chat API call**

| Side                 | What it sends/receives         | Example                                                                                     |
|:---------------------|:-------------------------------|:--------------------------------------------------------------------------------------------|
| **Your Python code** | request payload                | `system="You are..."`, `messages=[{"role": "user", "content": "Hello!"}]`, `max_tokens=200` |
| **LLM provider**     | runs the model on your payload | (server-side inference)                                                                     |
| **Your Python code** | response                       | a string with the model's reply                                                             |

The whole interaction is one HTTP request and one HTTP response — there is no persistent connection.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_api_anatomy.png" alt="A diagram showing two tall boxes connected by HTTPS arrows. Left cyan-bordered box 'YOUR PYTHON CODE' contains the chat call: 'client.chat(', 'system=\"You are...\",', 'messages=[ {role: \"user\", content: \"...\"} ],', 'max_tokens=200', ')'. At the bottom: '→ str (the reply)'. Right orange-bordered box 'LLM PROVIDER' lists: receives JSON payload, runs the model, generates tokens one at a time until end-of-sequence, bills you per token, returns JSON response, stateless — no memory of previous calls. Two grey arrows between the boxes labelled 'HTTPS request' (going right) and 'HTTPS response' (going left).">
  <div class="vis-caption">Anatomy of a single chat API call. Your code builds a request, sends it over HTTPS, the provider runs the model server-side, and a string comes back. The connection is stateless — there is no memory of previous calls on the server side.</div>
</div>

The provider's response also says why the model stopped. When the limit cut the answer, Claude reports `max_tokens`, OpenAI `length` and Gemini `MAX_TOKENS`. `llm_client.py` passes on only the text, so in the lab you judge by how the last sentence ends.

---

## Concept: What are tokens?

LLMs don't process characters or words. They process **tokens**, and each model family splits text in its own way. These counts come from `o200k_base`, a tokenizer that OpenAI publishes:

- A common word: `"the"` → 1 token
- A longer word: `"cybersecurity"` → 3 tokens at the start of a text, 1 token after a space
- A number: `"12345"` → 2 tokens
- A code symbol: `"{}"` → 1 token
- An IP address: `"45.33.32.156"` → 7 tokens

```text
"Analyse this log entry for threats"
 → ["Analyse", " this", " log", " entry", " for", " threats"]
 → 6 tokens
```

OpenAI's older `cl100k_base` needs 7 tokens for the same sentence, because it splits `Analyse` in two.

Pricing and context limits are measured in tokens:

1. **You pay per token, in both directions.** There is one price for the tokens you send (input) and a higher one for the tokens the model writes (output). A request that sends 2,000 tokens to get 200 tokens back costs `2000 × input_price + 200 × output_price`. `max_tokens` caps the output side only: it has no effect on how much you send.
2. **The context window is a number of tokens.** What does not fit must be summarised, retrieved or left out.

The vendors' own rules of thumb for 100 tokens of English are [75 words for OpenAI](https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens), [60 to 80 for Gemini](https://aistudio.google.com/docs/tokens) and [about 55 for the newest Claude models](https://platform.claude.com/docs/en/models/overview). Claude Sonnet 4.6, which `llm_client.py` calls, still has an older tokenizer with about 75 words. Security text needs more tokens, because IP addresses, CVE numbers and commands split into many pieces. The three cloud models in `llm_client.py` have context windows of about 1 million tokens, which is more than 500,000 English words.

**Tokenisation of one sentence (`o200k_base`)**

| Position | Source word | Token (with leading space when relevant) |
|---------:|:------------|:-----------------------------------------|
|        1 | Analyse     | `"Analyse"`                              |
|        2 | this        | `" this"`                                |
|        3 | log         | `" log"`                                 |
|        4 | entry       | `" entry"`                               |
|        5 | for         | `" for"`                                 |
|        6 | threats     | `" threats"`                             |

Total: **6 tokens** for `"Analyse this log entry for threats"`. Each token is what the model actually sees and what counts toward your context window and bill.

---

## Concept: The `llm_client.py` abstraction

This course uses a helper that auto-detects which provider you have set. It sits in `stage4_genai/`, two levels above the exercise folders:

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from llm_client import get_client

provider, client = get_client()
# provider is "claude", "openai", "gemini" or "ollama"
# client.chat(system=..., messages=..., max_tokens=...) returns a string
```

The same code works with any provider.

---

## What each task asks you to do

### Task 1: Load the client

Import and initialise `get_client()`. Print the provider name.

### Task 2: First call: ask about a security concept

Send one message asking the model to explain a security concept in 2 sentences. Print the response.

### Task 3: Analyse a log entry

Send a log entry to the model and ask it to identify the threat. Print the response.

### Task 4: Token limit experiment (bonus)

Make the same request with `max_tokens=50` and `max_tokens=400`. Observe where each response stops.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
