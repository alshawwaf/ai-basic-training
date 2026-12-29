# Lab — Exercise 4: Multi-Turn Conversation

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_conversation.py` in this folder.

---

## Step 2: Add the imports, client setup, and system prompt

The analyst system prompt is designed for progressive incident analysis — each new message should build on the previous context rather than treating each turn as an isolated question.

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from llm_client import get_client

provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

print(f"Provider: {provider}\n")

ANALYST_SYSTEM = """You are a senior incident responder at a MSSP.
When given information about a potential security incident, analyse it progressively —
each message will reveal more detail. Build your understanding cumulatively.
Be concise: 3-5 sentences per response, bullet points for recommendations,
never more than 150 words in total."""
```

---

## Step 3: Two-turn conversation demonstrating context retention

The second question says "that technique", which only makes sense in context. The model can resolve the reference because the full conversation history is sent with every call.

Add this to your file:

```python
messages = []

turn1_q = "What MITRE technique describes credential dumping from LSASS?"
messages.append({"role": "user", "content": turn1_q})
reply1 = client.chat(system=ANALYST_SYSTEM, messages=messages, max_tokens=600)
messages.append({"role": "assistant", "content": reply1})

print(f"[Turn 1] User: {turn1_q}")
print(f"[Turn 1] Analyst: {reply1}\n")

turn2_q = "What are the top 2 indicators of compromise for that technique?"
messages.append({"role": "user", "content": turn2_q})
reply2 = client.chat(system=ANALYST_SYSTEM, messages=messages, max_tokens=600)
messages.append({"role": "assistant", "content": reply2})

print(f"[Turn 2] User: {turn2_q}")
print(f"[Turn 2] Analyst: {reply2}")
```

Run your file. The right answer to turn 1 is [T1003.001](https://attack.mitre.org/techniques/T1003/001/) (OS Credential Dumping: LSASS Memory). The second call sends three messages: your first question, the model's answer and the follow-up. Check that the second response is still about LSASS, although your question does not name it. To see what the history does, send the follow-up alone with `messages=[{"role": "user", "content": turn2_q}]`: now the model cannot know which technique you mean.

---

## Step 4: Three-turn incident investigation

Each turn reveals one more piece of evidence. A fresh `messages` list starts the incident investigation as a separate conversation so context from Step 3 does not bleed in.

```python
INCIDENT_TURNS = [
    "We've detected unusual outbound traffic from WORKSTATION-042 in the last 30 minutes. What are the most likely explanations?",
    "Update: logs show powershell.exe was spawned by winword.exe with an encoded base64 command. How does this change your assessment?",
    "Final update: the endpoint connected to 185.219.47.33 on port 443 within 2 seconds of the PowerShell execution. What is your threat assessment and recommended immediate actions?",
]

print("\n=== Incident Investigation ===\n")
messages = []
for i, user_turn in enumerate(INCIDENT_TURNS, 1):
    messages.append({"role": "user", "content": user_turn})
    reply = client.chat(system=ANALYST_SYSTEM, messages=messages, max_tokens=600)
    messages.append({"role": "assistant", "content": reply})
    print(f"[Turn {i}] User: {user_turn}")
    print(f"[Turn {i}] Analyst: {reply}\n")
```

Run your file and check that the third response draws on all three messages. Together they point to a malicious document: Word started an encoded PowerShell command, and within 2 seconds the endpoint connected out, most likely to fetch a payload or to reach a command-and-control (C2) server. Isolating the workstation is a sensible first action. A single connection does not prove a C2 channel, so see whether the model says what still has to be confirmed.

---

## Step 5: Print the full conversation history

This lets you review the complete incident thread and verify the model built understanding progressively across all three turns.

```python
print("=== Full Conversation History ===")
for msg in messages:
    role_label = "USER   " if msg["role"] == "user" else "ANALYST"
    one_line = msg["content"].replace("\n", " ")
    print(f"[{role_label}] {one_line[:120]}...")

print(f"\nTotal turns: {len(INCIDENT_TURNS)} | Total messages: {len(messages)}")
```

Run your file. The `USER` lines are your own messages, cut at 120 characters. The `ANALYST` lines differ on every run:

```text
=== Full Conversation History ===
[USER   ] We've detected unusual outbound traffic from WORKSTATION-042 in the last 30 minutes. What are the most likely explanatio...
[ANALYST] <first 120 characters of the model's first response>...
[USER   ] Update: logs show powershell.exe was spawned by winword.exe with an encoded base64 command. How does this change your as...
[ANALYST] <first 120 characters of the second response>...
[USER   ] Final update: the endpoint connected to 185.219.47.33 on port 443 within 2 seconds of the PowerShell execution. What is ...
[ANALYST] <first 120 characters of the third response>...

Total turns: 3 | Total messages: 6
```

---

## Step 6: Interactive mode (bonus)

A simple REPL that maintains conversation history lets you have an open-ended investigation session. The loop exits when you type `quit` or `exit`.

```python
if __name__ == "__main__":
    repl_messages = []
    print("\nSecurity Analyst Assistant (type 'quit' to exit)")
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        if not user_input:
            continue
        repl_messages.append({"role": "user", "content": user_input})
        reply = client.chat(system=ANALYST_SYSTEM, messages=repl_messages, max_tokens=600)
        repl_messages.append({"role": "assistant", "content": reply})
        print(f"Analyst: {reply}")

print("\n--- Exercise 4 complete. Workshop finished! Open solution_conversation.py to compare. ---")
print("--- Next: stage4_genai/04_rag/ ---")
```

Run your file and type a few security questions to test the interactive loop. Type `quit` to exit.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_conversation.py](solution_conversation.py). The solution sends the same messages with the same limits and adds a banner line above each task. The model's words differ on every run.

**Next step**

- Back to the [lesson index](../README.md)
