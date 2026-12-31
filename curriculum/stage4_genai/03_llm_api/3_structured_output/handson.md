# Lab: Structured JSON Output

You turn four log entries into records with fixed fields, catch answers that cannot be used, and print the result as a table.

## Step 1: Set up the client and the data

Create `03_structured_output.py` in this folder. The four entries range from a clear attack to a harmless backup job. The harmless one matters: a classifier that calls everything an attack is of no use.

```python
import json
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from llm_client import get_client

provider, client = get_client()
if client is None:
    print("No provider set. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, "
          "GOOGLE_API_KEY or OLLAMA_MODEL.")
    exit(1)

LOGS = [
    "Failed login for root from 45.33.32.156 — 198 attempts in 60 seconds",
    "powershell.exe -EncodedCommand JABjAGwAaQBlAG4AdAAgAD0A... "
    "spawned by winword.exe",
    "Scheduled task 'DailyBackup' completed successfully — 0 errors",
    "nmap scan from 10.0.1.200 to 10.0.2.0/24, 65535 ports scanned in 120s",
]
```

## Step 2: Describe the format

The prompt names every field, its type and the allowed values. It also gives the model a way out: the technique ID may be `"none"`. The backslash joins two lines, so that the model sees one.

```python
JSON_SYSTEM = """You are a log classification API.
Respond ONLY with valid JSON. No prose, no markdown code blocks, \
no explanation outside JSON.
Return exactly these fields:
  threat_type: string (short identifier, e.g. "brute_force")
  technique_id: string (MITRE ATT&CK ID like "T1110", or "none" if not applicable)
  severity: one of "Critical", "High", "Medium", "Low"
  confidence: number between 0.0 and 1.0
  summary: string (one sentence describing the finding)"""

REQUIRED_FIELDS = ["threat_type", "technique_id", "severity",
                   "confidence", "summary"]
```

## Step 3: Parse and check

The function removes a code fence, parses the text and checks the fields. If the answer cannot be used, it raises an error with the reason.

```python
def parse_json_response(text):
    text = text.strip()
    if text.startswith("```"):
        for part in text.split("```"):
            part = part.strip()
            if part.startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                text = part
                break
    data = json.loads(text)

    missing = [field for field in REQUIRED_FIELDS if field not in data]
    if missing:
        raise ValueError(f"missing field(s): {', '.join(missing)}")
    record = {field: str(data[field]) for field in REQUIRED_FIELDS}
    record["confidence"] = float(data["confidence"])
    return record
```

## Step 4: Try one log entry

Start with one entry before you loop over all of them. If the answer cannot be used, the script says why and shows the raw text.

```python
raw = client.chat(system=JSON_SYSTEM, max_tokens=200,
                  messages=[{"role": "user", "content": LOGS[0]}])
print("\n--- Log 1 ---")
try:
    data = parse_json_response(raw)
    for key in REQUIRED_FIELDS:
        print(f"  {key:<12} : {data[key]}")
except (ValueError, TypeError) as err:
    print(f"WARNING: The answer cannot be used: {err}")
    print(f"Raw response: {raw}")
```

You see five lines, one for each field, or a warning with the reason.

## Step 5: Process all four

One bad answer must not stop the whole run. The loop stores `None` for it and goes on with the next entry.

```python
results = []
for i, log in enumerate(LOGS, 1):
    print(f"Processing log {i}/{len(LOGS)}...")
    raw = client.chat(system=JSON_SYSTEM, max_tokens=200,
                      messages=[{"role": "user", "content": log}])
    try:
        parsed = parse_json_response(raw)
        parsed["log"] = log[:50]
        results.append(parsed)
    except (ValueError, TypeError) as err:
        print(f"WARNING: The answer for log {i} cannot be used: {err}")
        print(f"Raw response: {raw}")
        results.append(None)
```

> **Tip:** Set `max_tokens=20` here for one run. All four answers are cut off, and you see four warnings instead of a crash.

## Step 6: Print the table

```python
print("\nSeverity   | Technique  | Conf | Summary")
print("-----------+------------+------+" + "-" * 58)
for r in results:
    if r is None:
        print("[no usable answer]")
        continue
    print(f"{r['severity']:<10} | {r['technique_id']:<10} | "
          f"{r['confidence']:.2f} | {r['summary'][:55]}")
```

Compare the IDs with MITRE ATT&CK. Expect [T1110](https://attack.mitre.org/techniques/T1110/) for log 1, [T1059.001](https://attack.mitre.org/techniques/T1059/001/) for log 2, none for the backup and [T1046](https://attack.mitre.org/techniques/T1046/) for log 4. Another ID is not always wrong: log 2 also fits [T1204.002](https://attack.mitre.org/techniques/T1204/002/), Malicious File.

The parser does not check whether `severity` is one of the four allowed words. Add that check yourself: it is one `if` and one `raise`.

Compare your file with [solution_structured_output.py](solution_structured_output.py). It uses the same logs, prompt and limits.
