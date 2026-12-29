# Exercise 1 — Your First LLM API Call
#
# Demonstrates the chat API structure: system prompt, messages, max_tokens.
# Works with Claude, OpenAI, Gemini, or Ollama -- whichever you have configured.
#
# Set ONE of these in the terminal in which you start this script:
#   ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY,
#   or OLLAMA_MODEL (a local model, e.g. huihui_ai/qwen3.5-abliterated:2B)
#   PowerShell:      $env:ANTHROPIC_API_KEY="your-key-here"
#   Command Prompt:  set ANTHROPIC_API_KEY=your-key-here
#   Mac/Linux:       export ANTHROPIC_API_KEY="your-key-here"

import sys
import os

# The shared LLM client, llm_client.py, is two folders up from this script.
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
# The training site runs a temporary copy, started in this folder, so look from here too.
sys.path.append(os.path.join("..", ".."))
from llm_client import get_client

# ============================================================
#   TASK 1: Load the client
# ============================================================
print("=" * 60)
print("  TASK 1: Load the LLM Client")
print("=" * 60)

# get_client() auto-detects which API key is set and returns
# a (provider_name, client) tuple with a unified .chat() interface
provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

print(f"\nProvider: {provider}")
print("Client loaded successfully.")


# ============================================================
#   TASK 2: First call — ask about a security concept
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: First API Call")
print("=" * 60)

# Every LLM API call has three key parameters:
#   system     — sets the model's role/persona (invisible to the user)
#   messages   — the conversation history as a list of role/content dicts
#   max_tokens — hard cap on response length (100 tokens ~ 55 to 80 words)
question = "What is lateral movement? Explain in 2 sentences."
response = client.chat(
    system="You are a concise cybersecurity instructor.",
    messages=[{"role": "user", "content": question}],
    max_tokens=200,
)

print(f"\nQ: {question}")
print(f"A: {response}")


# ============================================================
#   TASK 3: Analyse a log entry
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Analyse a Log Entry")
print("=" * 60)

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


# ============================================================
#   TASK 4 (Bonus): Token limit experiment
# ============================================================
print("\n" + "=" * 60)
print("  TASK 4 (Bonus): Token Limit Experiment")
print("=" * 60)

# The same question with two different max_tokens values.
# A reply that needs more than the limit is cut off where the limit falls.
for limit in [50, 400]:
    response = client.chat(
        system="You are a SOC analyst. Give a threat analysis in under 120 words.",
        messages=[{"role": "user", "content": f"Analyse this log entry:\n{log_entry}"}],
        max_tokens=limit,
    )
    print(f"\n--- max_tokens={limit} ---")
    print(response)

print("\nKey takeaway: max_tokens is a hard upper limit on output length.")
print("Too low and the response is cut off, usually mid-sentence. The model does not know")
print("the limit, so ask for a short answer in the prompt and leave some room above it.")
print("You pay for the tokens the model writes, not for the limit.")

print("\n--- Exercise 1 complete. Move to ../2_system_prompts/solution_system_prompts.py ---")
