# Working with LLM APIs

One call, three inputs: a system prompt, the message history and a token limit. The same code works with Claude, OpenAI, Gemini or a local Ollama model.

**Before this:** [Lesson 4.2](../02_huggingface/README.md)

---

## Concept: Directing a powerful model with natural language

HuggingFace models are task-specific (summarise this, classify that). A conversational LLM API gives you a general-purpose AI that you direct entirely through natural language instructions — the **system prompt**.

This lesson works with **Claude, OpenAI, Gemini, or Ollama** — set whichever you have:

```powershell
# Claude (recommended)
$env:ANTHROPIC_API_KEY = "your-key-here"

# OpenAI
$env:OPENAI_API_KEY = "your-key-here"

# Gemini (free tier available)
$env:GOOGLE_API_KEY = "your-key-here"

# Ollama (local, no key needed)
$env:OLLAMA_MODEL = "huihui_ai/qwen3.5-abliterated:2B"
```

These lines are for PowerShell. In the Command Prompt write `set ANTHROPIC_API_KEY=your-key-here`, and on macOS and Linux `export ANTHROPIC_API_KEY=your-key-here`. The `set` form does nothing in PowerShell, and it gives no error there.

The [llm_client.py](../llm_client.py) helper auto-detects which provider you have set and wraps it in a common interface, so the rest of the code is identical regardless of provider. It calls `claude-sonnet-4-6`, `gpt-6-luna` or `gemini-3.5-flash-lite`, or the Ollama model you name:

```python
from llm_client import get_client
provider, client = get_client()   # auto-detects your key

response = client.chat(
    system="You are a threat intelligence analyst. Be concise and technical.",
    messages=[{"role": "user", "content": "Analyse this log entry: ..."}]
)
```

---

## The system prompt: your most powerful tool

The system prompt defines the model's behaviour for the entire conversation:

```python
system = """
You are a cybersecurity analyst specialising in threat intelligence.
When given a log entry or IOC:
1. Identify the attack technique (MITRE ATT&CK if applicable)
2. Assess severity (Critical/High/Medium/Low)
3. Recommend immediate response actions
Always be concise. Use bullet points for recommendations.
"""
```

Whatever the system prompt leaves open, the model decides for itself: role, format, length and focus.

---

## The messages format

Conversations are a list of alternating user and assistant messages:

```python
messages = [
    {"role": "user", "content": "What does this log mean?"},
    {"role": "assistant", "content": "This indicates a brute force attack..."},
    {"role": "user", "content": "What should I do about it?"},
]
```

You maintain conversation history manually — just append each turn and send the full list.

---

## Structured output

Ask for JSON in the system prompt when a program has to read the answer:

```python
system = "Always respond with valid JSON only. No prose."
prompt = "Classify this alert as JSON with fields: tactic, severity, confidence"
```

This is how you integrate an LLM into automated security pipelines. The instruction is a request, not a guarantee, so your code has to check the response. [Lecture 3](3_structured_output/lecture.md) shows how, and links to the vendors' structured outputs, which enforce a JSON schema.

---

## Setup

```bash
# Install only the one you use
pip install anthropic            # Claude
pip install openai               # OpenAI
pip install google-genai         # Gemini
pip install ollama               # Ollama (local)
```

---

## Running locally with Ollama

Ollama lets you run open-source LLMs entirely on your own machine — no API key, no internet connection required after the initial model download.

**Why this matters for security work:**

- Sensitive data (malware samples, IR reports, CVE details) never leaves your machine
- Works in air-gapped or restricted network environments
- No usage costs, no rate limits

**Setup:**

1. Download and install Ollama from [ollama.com](https://ollama.com).
2. Pull the model. This is a one-time download of 1.9 GB.
3. Set the environment variable. No API key is needed.

```bash
ollama pull huihui_ai/qwen3.5-abliterated:2B

# Windows (Command Prompt)
set OLLAMA_MODEL=huihui_ai/qwen3.5-abliterated:2B

# Windows (PowerShell)
$env:OLLAMA_MODEL = "huihui_ai/qwen3.5-abliterated:2B"

# macOS and Linux
export OLLAMA_MODEL=huihui_ai/qwen3.5-abliterated:2B
```

All Stage 4 scripts then use your local model, with no code changes, as long as no cloud key is set. The helper checks the cloud keys first, so read the `Provider:` line it prints before you send anything sensitive.

"Abliterated" means that somebody has reduced the model's safety filtering, so it is less likely to decline a security question. [Its own page](https://ollama.com/huihui_ai/qwen3.5-abliterated) recommends it for research, testing or controlled environments, not for production.

**Trade-off to be aware of:** Local models are generally less capable than cloud APIs for complex reasoning tasks like RAG. For development and learning they work well; for production security tooling, a cloud API usually gives better results.

---

## API cost awareness (cloud providers)

Cloud providers charge per token, with one price for the tokens you send (input) and a higher one for the tokens the model writes (output). Prices per million tokens of the models that `llm_client.py` uses (December 2026):

| Model | Input | Output | Current prices |
|:--|:--|:--|:--|
| Claude Sonnet 4.6 | $3 | $15 | [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) |
| GPT-6 Luna | $0.10 | $0.50 | [OpenAI](https://developers.openai.com/api/docs/models/gpt-6-luna) |
| Gemini 3.5 Flash-Lite | $0.30 (free tier: $0) | $2.50 (free tier: $0) | [Google](https://aistudio.google.com/docs/pricing) |

Google uses what you send on the free tier to improve its products, so keep real logs out of it.

To estimate one call, multiply each count by its price. A 1,000-word security document is about 1,700 input tokens: that is the average for the 31 documents of this stage, counted with OpenAI's `o200k_base` tokenizer. The answer costs at most `max_tokens` output tokens. With 400 tokens out, analysing that document costs about $0.01 with Claude Sonnet 4.6 and less than $0.002 with the other two. Ollama runs on your own machine and has no usage cost.

---

## What to notice when you run it

1. How the system prompt shapes the response format
2. Multi-turn conversation maintaining context
3. Structured JSON output for pipeline integration
4. Response time: the model writes token by token, so a longer answer takes longer

---

## Workshop

You will call an LLM API to build a threat intelligence assistant. Starting from a single prompt and response, you progress to prompt engineering, structured JSON output and multi-turn conversations: the practical skills you need for every AI-powered security tool.

All exercises use the same `llm_client.py` helper. Set one provider first, as shown at the top of this page, and work through the exercises in order. The **Run** button of the training site never passes a key on, so start these scripts in your own terminal.

### Exercises

| # | Lecture | Lab | Solution | What you do |
|:--|:--|:--|:--|:--|
| 1 | [Your first LLM API call](1_first_api_call/lecture.md) | [Lab](1_first_api_call/handson.md) | [Script](1_first_api_call/solution_first_api_call.py) | Make one call and read the request and the response |
| 2 | [System prompt design](2_system_prompts/lecture.md) | [Lab](2_system_prompts/handson.md) | [Script](2_system_prompts/solution_system_prompts.py) | Give the model a security analyst role, format and tone |
| 3 | [Structured JSON output](3_structured_output/lecture.md) | [Lab](3_structured_output/handson.md) | [Script](3_structured_output/solution_structured_output.py) | Get JSON a pipeline can parse, and catch bad responses |
| 4 | [Multi-turn conversation](4_conversation/lecture.md) | [Lab](4_conversation/handson.md) | [Script](4_conversation/solution_conversation.py) | Keep context across turns in an incident investigation |

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Run an exercise

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage4_genai/03_llm_api/1_first_api_call/solution_first_api_call.py
```

### Tips

- The `llm_client.py` file in the `stage4_genai` folder picks the provider automatically.
- If no provider is set, the script lists what you can set and stops.
- Each cloud call costs a small amount. `max_tokens` caps the answer you pay for: the exercises use 50 to 600, and 1,500 for the one prompt that sets no length.

**Next lesson**

- [Lesson 4.4: RAG](../04_rag/README.md). The model has a knowledge cutoff and does not know your internal documents. RAG fixes both
- Back to [Stage 4](../README.md)
