# Lab: Your First API Call

You load the shared client, ask one question, let the model analyse a log line, and see what a token limit does. The labels in the output are fixed; the model's words differ on every run.

> **Note:** You need one provider: Claude, OpenAI, Gemini or a local model with Ollama. The [lesson overview](../README.md) shows how to set it. The Run button of this site never passes a key on, so start your file in your own terminal.

## Step 1: Load the client

Create `01_first_api_call.py` in this folder. The helper `llm_client.py` sits two folders up, so the script adds that path first. If nothing is set up, `client` is `None` and the script stops with a clear message.

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from llm_client import get_client

provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, "
          "GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

print(f"\nProvider: {provider}")
print("Client loaded successfully.")
```

Run the file. The helper prints the first line, your code the other two. With Claude you see:

```text
Provider: Claude (Anthropic)

Provider: claude
Client loaded successfully.
```

## Step 2: Ask one question

`client.chat()` takes the three inputs from the lecture and returns a plain string.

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

You get the question and two sentences written by the model.

## Step 3: Analyse a log entry

Now the system prompt also sets the content and the format of the answer. Three bullets keep it short and in a fixed order.

```python
log_entry = "Failed login for root from 45.33.32.156 (198 attempts in 60 seconds)"

response = client.chat(
    system=(
        "You are a SOC analyst. When given a log entry, identify the threat type, "
        "severity (Critical/High/Medium/Low), and one recommended action. "
        "Be concise — 3 short bullet points maximum."
    ),
    messages=[{"role": "user", "content": f"Analyse this log entry:\n{log_entry}"}],
    max_tokens=400,
)

print(f"\nLog: {log_entry}")
print(f"Analysis:\n{response}")
```

Check the answer before you trust it. 198 failed logins for one account in a minute point to a brute-force attack, [T1110](https://attack.mitre.org/techniques/T1110/) in MITRE ATT&CK. The log line does not name the service. If the model writes "SSH", it filled that in by itself.

## Step 4: Change the token limit (bonus)

Send the same request twice, with a limit of 50 and of 400 tokens:

```python
for limit in [50, 400]:
    response = client.chat(
        system="You are a SOC analyst. Give a threat analysis in under 120 words.",
        messages=[{"role": "user", "content": f"Analyse this log entry:\n{log_entry}"}],
        max_tokens=limit,
    )
    print(f"\n--- max_tokens={limit} ---")
    print(response)
```

The first reply breaks off, usually in the middle of a sentence. The second should be complete, because 120 words fit into 400 tokens.

> **Tip:** If a reply looks unfinished in your own scripts, look at the limit first. Do not ask the model to "continue" before you have raised it.

Compare your file with [solution_first_api_call.py](solution_first_api_call.py). It sends the same prompts with the same limits and prints a banner above each task.
