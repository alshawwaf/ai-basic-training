# Exercise 3 — Structured JSON Output
#
# Instructs the LLM to return machine-readable JSON instead of prose,
# parses the response, and prints a formatted results table.
# Works with Claude, OpenAI, Gemini, or Ollama -- whichever you have configured.
#
# Set ONE of these in the terminal in which you start this script:
#   ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY,
#   or OLLAMA_MODEL (a local model, e.g. huihui_ai/qwen3.5-abliterated:2B)
#   PowerShell:      $env:ANTHROPIC_API_KEY="your-key-here"
#   Command Prompt:  set ANTHROPIC_API_KEY=your-key-here
#   Mac/Linux:       export ANTHROPIC_API_KEY="your-key-here"

import json
import sys
import os

# The shared LLM client, llm_client.py, is two folders up from this script.
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
# The training site runs a temporary copy, started in this folder, so look from here too.
sys.path.append(os.path.join("..", ".."))
from llm_client import get_client

provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

print(f"Provider: {provider}\n")


# ============================================================
#   Data and System Prompt
# ============================================================

# Four log entries ranging from clearly malicious to benign
LOGS = [
    "Failed login for root from 45.33.32.156 — 198 attempts in 60 seconds",
    "powershell.exe -EncodedCommand JABjAGwAaQBlAG4AdAAgAD0A... spawned by winword.exe",
    "Scheduled task 'DailyBackup' completed successfully — 0 errors",
    "nmap scan from 10.0.1.200 to 10.0.2.0/24, 65535 ports scanned in 120s",
]

# The system prompt tells the model it is a classification API
# and must return ONLY JSON — no prose, no markdown
JSON_SYSTEM = """You are a log classification API.
Respond ONLY with valid JSON. No prose, no markdown code blocks, no explanation outside JSON.
Return exactly these fields:
  threat_type: string (short identifier, e.g. "brute_force")
  technique_id: string (MITRE ATT&CK ID like "T1110", or "none" if not applicable)
  severity: one of "Critical", "High", "Medium", "Low"
  confidence: number between 0.0 and 1.0
  summary: string (one sentence describing the finding)"""


REQUIRED_FIELDS = ["threat_type", "technique_id", "severity", "confidence", "summary"]


def parse_json_response(text):
    """Parse the model's JSON and check it. Raises ValueError or TypeError if it cannot be used."""
    text = text.strip()
    if text.startswith("```"):
        parts = text.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                text = part
                break
    data = json.loads(text)

    # The model may leave a field out, or send the confidence as text
    missing = [field for field in REQUIRED_FIELDS if field not in data]
    if missing:
        raise ValueError(f"missing field(s): {', '.join(missing)}")
    record = {field: str(data[field]) for field in REQUIRED_FIELDS}
    record["confidence"] = float(data["confidence"])
    return record


# ============================================================
#   TASK 1: Get structured JSON for one log entry
# ============================================================
print("=" * 60)
print("  TASK 1: Structured JSON for One Log Entry")
print("=" * 60)

# Send a single log entry and parse the JSON response
raw = client.chat(
    system=JSON_SYSTEM,
    messages=[{"role": "user", "content": LOGS[0]}],
    max_tokens=200,
)

print("\n--- Log 1 ---")
try:
    data = parse_json_response(raw)
    for key in REQUIRED_FIELDS:
        print(f"  {key:<12} : {data[key]}")
except (ValueError, TypeError) as err:
    print(f"WARNING: The answer cannot be used: {err}")
    print(f"Raw response: {raw}")


# ============================================================
#   TASK 2: Process all 4 log entries
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: Process All Log Entries")
print("=" * 60)

# Loop over every log, call the API, parse JSON, collect results
results = []
for i, log in enumerate(LOGS, 1):
    print(f"Processing log {i}/{len(LOGS)}...")
    raw = client.chat(
        system=JSON_SYSTEM,
        messages=[{"role": "user", "content": log}],
        max_tokens=200,
    )
    try:
        parsed = parse_json_response(raw)
        parsed["log"] = log[:50]
        results.append(parsed)
    except (ValueError, TypeError) as err:      # no valid JSON, a missing field or a wrong value
        print(f"WARNING: The answer for log {i} cannot be used: {err}")
        print(f"Raw response: {raw}")
        results.append(None)


# ============================================================
#   TASK 3: Print a formatted results table
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Formatted Results Table")
print("=" * 60)

# Aligned table with severity, technique, confidence, and summary
print("\nSeverity   | Technique  | Conf | Summary")
print("-----------+------------+------+" + "-" * 58)
for r in results:
    if r is None:
        print("[no usable answer]")
        continue
    print(f"{r['severity']:<10} | {r['technique_id']:<10} | {r['confidence']:.2f} | {r['summary'][:55]}")

print("\n--- Exercise 3 complete. Move to ../4_conversation/solution_conversation.py ---")
