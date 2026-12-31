# Lab: Multi-Turn Conversation

You keep a message list by hand, feed the model an incident in three pieces, and end with a small assistant that you can talk to.

## Step 1: Set up the client and the role

Create `04_conversation.py` in this folder. The system prompt tells the model that the evidence arrives in pieces, so it should build on what it has instead of starting again each time.

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from llm_client import get_client

provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, "
          "GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

ANALYST_SYSTEM = """You are a senior incident responder at a MSSP.
When given information about a potential security incident, \
analyse it progressively —
each message will reveal more detail. Build your understanding cumulatively.
Be concise: 3-5 sentences per response, bullet points for recommendations,
never more than 150 words in total."""
```

## Step 2: Write one turn as a function

Each turn does the same three things: add the question, send the list, add the reply.

```python
def turn(messages, question):
    messages.append({"role": "user", "content": question})
    reply = client.chat(system=ANALYST_SYSTEM, messages=messages, max_tokens=600)
    messages.append({"role": "assistant", "content": reply})
    return reply
```

## Step 3: Ask a question and a follow-up

The second question does not name the technique, so it depends on the first answer.

```python
messages = []
for n, question in enumerate([
    "What MITRE technique describes credential dumping from LSASS?",
    "What are the top 2 indicators of compromise for that technique?",
], 1):
    print(f"\n[Turn {n}] User: {question}")
    print(f"[Turn {n}] Analyst: {turn(messages, question)}")
```

The right answer to turn 1 is [T1003.001](https://attack.mitre.org/techniques/T1003/001/), LSASS Memory. Turn 2 says only "that technique", so check that the reply is still about LSASS.

> **Tip:** Call `turn([], "What are the top 2 indicators of compromise for that technique?")` once. The list is empty, and the model cannot know what you mean.

## Step 4: Investigate an incident

A new list keeps the first conversation out of this one.

```python
INCIDENT_TURNS = [
    "We've detected unusual outbound traffic from WORKSTATION-042 in the last "
    "30 minutes. What are the most likely explanations?",
    "Update: logs show powershell.exe was spawned by winword.exe with an encoded "
    "base64 command. How does this change your assessment?",
    "Final update: the endpoint connected to 185.219.47.33 on port 443 within "
    "2 seconds of the PowerShell execution. What is your threat assessment and "
    "recommended immediate actions?",
]

print("\n=== Incident Investigation ===\n")
messages = []
for i, user_turn in enumerate(INCIDENT_TURNS, 1):
    print(f"[Turn {i}] User: {user_turn}")
    print(f"[Turn {i}] Analyst: {turn(messages, user_turn)}\n")
```

The third reply should use all three messages: a malicious document started PowerShell, and the computer connected out. Isolating it is a sensible first action. One connection does not prove a command-and-control channel, so look whether the model says what is still unconfirmed.

## Step 5: Print the history

The list is all the memory there is. Print it, cut to 120 characters a line, to see exactly what the last call sent and what came back.

```python
print("=== Full Conversation History ===")
for msg in messages:
    role_label = "USER   " if msg["role"] == "user" else "ANALYST"
    one_line = msg["content"].replace("\n", " ")
    print(f"[{role_label}] {one_line[:120]}...")

print(f"\nTotal turns: {len(INCIDENT_TURNS)} | Total messages: {len(messages)}")
```

You see six lines, `USER` and `ANALYST` in turn, and this last line:

```text
Total turns: 3 | Total messages: 6
```

## Step 6: Talk to it (bonus)

```python
repl_messages = []
print("\nSecurity Analyst Assistant (type 'quit' to exit)")
while True:
    user_input = input("\nYou: ").strip()
    if user_input.lower() in ("quit", "exit"):
        break
    if not user_input:
        continue
    print(f"Analyst: {turn(repl_messages, user_input)}")
```

The loop keeps its own list, so nothing from the incident above is in it. Give it a clue, ask about something else, then ask about the clue again. It still knows it, because the list does.

Compare your file with [solution_conversation.py](solution_conversation.py). It sends the same messages with the same limits and writes the three lines of `turn` out each time.
