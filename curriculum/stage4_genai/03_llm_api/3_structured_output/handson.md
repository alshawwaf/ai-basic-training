# Lab — Exercise 3: Structured JSON Output

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_structured_output.py` in this folder.

---

## Step 2: Add the imports and set up the client

`json` is needed to parse the model's response. The `sys.path` fix and `get_client()` pattern is identical to the previous exercises.

```python
import json
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from llm_client import get_client

provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

print(f"Provider: {provider}\n")
```

---

## Step 3: Define the data, system prompt, and JSON parser

The system prompt tells the model it is a classification API and must return only JSON — no prose. The `parse_json_response` helper strips markdown code fences that some models add around JSON output, parses the text, and then checks that every field is there. Valid JSON is not enough: a model can leave a field out, and the next line of your program would stop with a `KeyError`.

Add this to your file:

```python
LOGS = [
    "Failed login for root from 45.33.32.156 — 198 attempts in 60 seconds",
    "powershell.exe -EncodedCommand JABjAGwAaQBlAG4AdAAgAD0A... spawned by winword.exe",
    "Scheduled task 'DailyBackup' completed successfully — 0 errors",
    "nmap scan from 10.0.1.200 to 10.0.2.0/24, 65535 ports scanned in 120s",
]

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
```

---

## Step 4: Get structured JSON for one log entry

This confirms the model follows the JSON schema before you loop over all logs. Printing each field individually makes it easy to verify the response is correctly parsed. If the answer cannot be used, the script says why and goes on.

```python
raw = client.chat(
    system=JSON_SYSTEM,
    messages=[{"role": "user", "content": LOGS[0]}],
    max_tokens=200,
)

print("--- Log 1 ---")
try:
    data = parse_json_response(raw)
    for key in REQUIRED_FIELDS:
        print(f"  {key:<12} : {data[key]}")
except (ValueError, TypeError) as err:
    print(f"WARNING: The answer cannot be used: {err}")
    print(f"Raw response: {raw}")
```

Run your file. Your code prints the field names. The values come from the model and can differ on every run:

```text
--- Log 1 ---
  threat_type  : <short identifier>
  technique_id : <MITRE ATT&CK ID>
  severity     : <Critical, High, Medium or Low>
  confidence   : <number from 0.0 to 1.0>
  summary      : <one sentence>
```

If the answer cannot be used, you see a warning with the reason and the raw response instead.

---

## Step 5: Process all 4 logs

Looping over all logs with a progress indicator helps track where you are during the API calls, which can take a few seconds each.

```python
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
```

Output:

```text
Processing log 1/4...
Processing log 2/4...
Processing log 3/4...
Processing log 4/4...
```

If a response is not valid JSON or a field is missing, the loop prints a warning and the raw text, then goes on with the next log. To see that happen, set `max_tokens=20` in this step for one run. A complete answer takes about 50 tokens or more, so all four responses are cut off and none of them can be parsed.

---

## Step 6: Print a formatted results table

Aligning columns with f-string format specifiers (`:<10`, `:.2f`) makes the table easy to scan across all four logs at once.

```python
print("\nSeverity   | Technique  | Conf | Summary")
print("-----------+------------+------+" + "-" * 58)
for r in results:
    if r is None:
        print("[no usable answer]")
        continue
    print(f"{r['severity']:<10} | {r['technique_id']:<10} | {r['confidence']:.2f} | {r['summary'][:55]}")

print("\n--- Exercise 3 complete. Move to 04_conversation.py ---")
```

Output (the values in the rows can differ on every run):

```text
Severity   | Technique  | Conf | Summary
-----------+------------+------+----------------------------------------------------------
<one row for each of the four logs, filled in by the model>

--- Exercise 3 complete. Move to 04_conversation.py ---
```

Valid JSON can still hold a wrong answer, so compare the technique IDs with MITRE ATT&CK: [T1110](https://attack.mitre.org/techniques/T1110/) (Brute Force) for log 1, [T1059.001](https://attack.mitre.org/techniques/T1059/001/) (PowerShell) for log 2, none for the backup job and [T1046](https://attack.mitre.org/techniques/T1046/) (Network Service Discovery) for log 4. Another ID is not always wrong: log 2 also fits [T1204.002](https://attack.mitre.org/techniques/T1204/002/) (Malicious File). The `confidence` value is the model's own estimate, not a measured probability.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_structured_output.py](solution_structured_output.py). The solution uses the same logs and prompt and adds a banner line above each task.

**Next step**

- [Exercise 4: Multi-Turn Conversation](../4_conversation/lecture.md)
- Back to the [lesson index](../README.md)
