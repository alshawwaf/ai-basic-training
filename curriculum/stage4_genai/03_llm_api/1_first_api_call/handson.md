# Lab — Exercise 1: Your First LLM API Call

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_first_api_call.py` in this folder.

> Requires one of these set in your environment. The [lesson index](../README.md) shows how for each system:
>
> - `ANTHROPIC_API_KEY` (Claude, recommended)
> - `OPENAI_API_KEY`
> - `GOOGLE_API_KEY`
> - `OLLAMA_MODEL`, for example `huihui_ai/qwen3.5-abliterated:2B` (local, no key needed)
>
> The **Run** button of the training site never passes a key on, so start your file in your own terminal.

---

## Step 2: Add the imports

The `sys.path` fix allows Python to find `llm_client.py`, which sits two levels up in `stage4_genai/`. `get_client()` auto-detects whichever provider you have set.

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from llm_client import get_client
```

---

## Step 3: Load the client

`get_client()` returns a `(provider, client)` tuple. If nothing is configured, `client` is `None` and you should exit early rather than receive a cryptic error later.

Add this to your file:

```python
provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

print(f"Provider: {provider}")
print("Client loaded successfully.")
```

Run your file. The first line is printed by `get_client()` itself, the other two by your code. With another provider the names change. With Claude you should see:

```text
Provider: Claude (Anthropic)
Provider: claude
Client loaded successfully.
```

---

## Step 4: Make your first API call

`client.chat()` takes three parameters: `system` (the model's persona), `messages` (the conversation so far), and `max_tokens` (the hard output limit). It returns a plain string.

```python
question = "What is lateral movement? Explain in 2 sentences."
response = client.chat(
    system="You are a concise cybersecurity instructor.",
    messages=[{"role": "user", "content": question}],
    max_tokens=200,
)

print(f"\nQ: {question}")
print(f"A: {response}")
```

Run your file. The labels are always the same. The words after `A:` are the model's own and differ on every run:

```text
Q: What is lateral movement? Explain in 2 sentences.
A: <two sentences written by the model>
```

---

## Step 5: Analyse a security log entry

A well-designed system prompt sets the output format. Asking for three bullets keeps the answer short and in a fixed order, so it is quick to read. When a program has to read the answer, ask for JSON instead, as [lab 3](../3_structured_output/handson.md) does.

```python
LOG_ENTRY = "Failed login for root from 45.33.32.156 (198 attempts in 60 seconds)"

analysis = client.chat(
    system=(
        "You are a SOC analyst. When given a log entry, identify the threat type, "
        "severity (Critical/High/Medium/Low), and one recommended action. "
        "Be concise — 3 short bullet points maximum."
    ),
    messages=[{"role": "user", "content": f"Analyse this log entry:\n{LOG_ENTRY}"}],
    max_tokens=400,
)

print(f"\nLog: {LOG_ENTRY}")
print(f"Analysis:\n{analysis}")
```

Output (the analysis is worded differently on every run):

```text
Log: Failed login for root from 45.33.32.156 (198 attempts in 60 seconds)
Analysis:
<up to three bullet points from the model: threat type, severity, one action>
```

Check the answer before you trust it. 198 failed logins for one account in a minute is a brute-force attack, [T1110](https://attack.mitre.org/techniques/T1110/) in MITRE ATT&CK. The log line does not say which service was attacked, so if the model writes "SSH", it filled that in by itself.

---

## Step 6: Token limit experiment (bonus)

A reply that needs more than `max_tokens` is cut off where the limit falls. The limit is a hard ceiling, not a target length, and the model does not know it. So ask for a short answer in the prompt and leave some room above it.

```python
for limit in [50, 400]:
    resp = client.chat(
        system="You are a SOC analyst. Give a threat analysis in under 120 words.",
        messages=[{"role": "user", "content": f"Analyse this log entry:\n{LOG_ENTRY}"}],
        max_tokens=limit,
    )
    print(f"\n--- max_tokens={limit} ---")
    print(resp)

print("\n--- Exercise 1 complete. Move to 02_system_prompts.py ---")
```

Run your file. An analysis takes more than 50 tokens, so the first reply stops where the limit falls, usually in the middle of a sentence. The second reply should be complete, because 120 words fit into 400 tokens. If it also stops mid-sentence, the model wrote more than you asked for.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_first_api_call.py](solution_first_api_call.py). The solution sends the same prompts with the same limits and adds a banner line above each task. The model's words differ on every run.

**Next step**

- [Exercise 2: System Prompt Design](../2_system_prompts/lecture.md)
- Back to the [lesson index](../README.md)
