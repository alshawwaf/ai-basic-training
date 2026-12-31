# Your First API Call

How does a script ask a language model to read a log line? It sends one web request with three inputs and gets text back. There is no training, no GPU and no model file on your side. If you have ever queried a firewall's management API, you already know the pattern.

## Three inputs shape every call

A chat model takes a list of messages with roles and writes the next one. The four providers in this lesson share that idea, so one helper can call them all:

```python
response = client.chat(
    system="You are a SOC analyst. Be concise.",
    messages=[{"role": "user", "content": "Analyse this log entry: ..."}],
    max_tokens=200,
)
```

| Input | What it does | Think of it as |
|:--|:--|:--|
| `system` | Sets the role and the rules for the whole conversation | The job description |
| `messages` | Holds the conversation so far, each entry with a role | The case file |
| `max_tokens` | Caps the length of the reply | A hard stop, not a target |

The picture shows both ends of the call. Everything the model knows about your case travels in the request on the left.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_api_anatomy.png" alt="Two boxes joined by two arrows. Left, your Python code calls client.chat with system, messages and max_tokens and gets a string. Right, the LLM provider receives the JSON payload, runs the model, generates tokens one at a time until the end or max_tokens, bills per token and returns a JSON response. It keeps no memory of previous calls.">
  <div class="vis-caption">One HTTPS request out, one response back. The provider keeps no memory for the next call, so your code must send the context again.</div>
</div>

## Why a reply stops

You met tokens in the lesson How LLMs Work: the pieces of text that a model reads and writes. The model adds one token after another until it decides that the answer is complete, or until it reaches `max_tokens`.

The model does not know your limit. With `max_tokens=50`, an analysis of 120 words does not become shorter. It breaks off, often in the middle of a sentence. To get a short answer, ask for one in the prompt and leave some room above it.

The provider tells you which of the two happened. When the limit cut the answer, Claude reports `max_tokens`, OpenAI `length` and Gemini `MAX_TOKENS`. A script that acts on the reply should check this field first. The helper of this course returns only the text, so in the lab you judge by the last sentence.

> **Note:** Some models think before they answer, and that hidden text counts towards the limit too. With a small limit, nothing may be left for the answer.

## What a call costs

You pay for tokens in both directions, and written tokens cost more than read ones. These are the models that the helper calls, with prices per million tokens in December 2026:

| Model | Input | Output |
|:--|--:|--:|
| [Claude Sonnet 4.6](https://platform.claude.com/docs/en/about-claude/pricing) | $3.00 | $15.00 |
| [Gemini 3.5 Flash-Lite](https://aistudio.google.com/docs/pricing) | $0.30 | $2.50 |
| [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) | $0.10 | $0.50 |
| A local model with Ollama | none | none |

Take a security report of 1,000 words, which is about 1,700 tokens, and an answer of 400 tokens. With Claude Sonnet 4.6 that costs about 1 cent. One cent is nothing for a test. For 10,000 such reports a day it is about 110 dollars a day, so the choice of model and the length of the answer become design decisions. The step Choosing a Model helps with the first.

You pay for the tokens the model writes, not for the limit you set. A generous limit costs nothing until the model uses it. A long answer also takes longer, because the model writes it token by token.

## One helper, four providers

Each provider has its own library and its own names for the same three inputs. The file `llm_client.py` hides that difference. It looks for the provider you have set up and returns a client with one `chat()` function:

```python
from llm_client import get_client

provider, client = get_client()   # "claude", "openai", "gemini" or "ollama"
```

Everything else in the four labs stays the same, whichever provider you use. That is also good practice in a product: a customer who must change the model later changes one file.

> **Security angle:** Every call to a cloud model sends your prompt out of the network. A raw log line can carry user names, internal addresses or a customer's name, so decide what may leave before you automate. The API key is a credential like any other: keep it out of the code and replace it regularly, because whoever finds it spends your money. For data that must stay inside, run a local model and read the provider line that the helper prints before you send anything.

<!-- keeps the two boxes apart -->

> **Takeaway:** An LLM call is an ordinary web request: a role, a conversation and a length limit go out, text comes back. The limit cuts the answer; only the prompt makes it short.
