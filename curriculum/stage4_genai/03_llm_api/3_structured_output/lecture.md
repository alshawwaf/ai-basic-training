# Structured JSON Output

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_structured_output.py](solution_structured_output.py).

---

## What you will learn

- How to instruct an LLM to return JSON instead of prose
- How to parse the JSON response, and what to check before you use it
- How to handle malformed output gracefully
- Why structured output is essential for pipeline integration

---

## Concept: LLMs as classification APIs

When you need ML output to feed into another system, you need structured, parseable output — not prose. Compare:

**Prose response (hard to parse automatically):**

```text
The log entry indicates a brute-force attack. The severity is high because there were
198 failed attempts in 60 seconds. I recommend blocking the IP immediately.
```

**JSON response (machine-readable, with example values):**

```json
{
  "threat_type": "brute_force",
  "technique_id": "T1110",
  "severity": "High",
  "confidence": 0.92,
  "summary": "198 failed logins in 60 seconds point to a brute-force attack."
}
```

The JSON version can be consumed directly by a SIEM, ticketing system, or automated response playbook.

**Structured output — log entry to actionable record**

| Stage                | What it does                                  | Example                                                   |
|:---------------------|:----------------------------------------------|:----------------------------------------------------------|
| 1. Log entry         | raw text input                                | `"198 failed logins in 60s from 45.33.32.156"`            |
| 2. LLM call          | runs the model with a JSON-only system prompt | model returns a JSON string                               |
| 3. `json.loads()`    | parses to a Python dict                       | `{"threat_type": "brute_force", "severity": "High", ...}` |
| 4. Downstream system | consumes the dict directly                    | SIEM / SOAR / ticket system / response playbook           |

The whole point: every step after the LLM is just normal Python code working on a dict — no scraping, no regex on prose.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_json_pipeline.png" alt="A four-stage horizontal pipeline. Stage 1 grey 'Log entry' box contains '198 failed logins in 60s from 45.33.32.156'. Stage 2 cyan 'LLM call' box contains 'system: JSON only + user log'. Stage 3 orange 'json.loads()' box contains 'dict with threat_type, severity, ...'. Stage 4 green 'Downstream' box contains 'SIEM / ticket / SOAR playbook'. Arrows connect each stage. Caption below: 'every step after the LLM is normal Python on a dict — no scraping prose'.">
  <div class="vis-caption">The structured-output pipeline. The LLM is the only fuzzy step in the chain — everything before and after is deterministic plain Python. When the model returns JSON with a fixed set of fields, and your code checks it, downstream systems can use the answer directly.</div>
</div>

---

## Concept: How to request JSON output

The simplest technique, and the one the lab uses, is to tell the model in the system prompt:

```python
SYSTEM = """You are a log classification API.
Respond ONLY with valid JSON. No prose, no markdown code blocks, no explanation.
The JSON must have exactly these fields:
  threat_type: string
  technique_id: string (MITRE T-number or "none")
  severity: "Critical" | "High" | "Medium" | "Low"
  confidence: number between 0 and 1
  summary: string (one sentence)
"""
```

Then parse with:

```python
import json
data = json.loads(response)
```

This is a request, not a guarantee. When a pipeline depends on the format, use the provider's structured outputs, which make the response follow a JSON schema: [Claude](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs), [Gemini](https://aistudio.google.com/docs/structured-output) and [Ollama](https://docs.ollama.com/capabilities/structured-outputs) all offer them. Even then, a refusal or the token limit can end a response early, so keep the error handling. `llm_client.py` does not use structured outputs.

**From prompt to Python dict**

| Step                      | What you have                                                                   | Type                 |
|:--------------------------|:--------------------------------------------------------------------------------|:---------------------|
| 1. Prompt                 | system prompt + user log entry                                                  | strings              |
| 2. Model output           | `'{"threat_type": "brute_force", "severity": "High", "confidence": 0.92, ...}'` | str (JSON text)      |
| 3. `json.loads(response)` | `{"threat_type": "brute_force", "severity": "High", "confidence": 0.92, ...}`   | dict                 |
| 4. Field access           | `data["severity"]` → `"High"`, `data["confidence"]` → `0.92`                    | normal Python values |

---

## Concept: Handling malformed output

LLMs sometimes wrap JSON in markdown:

````text
```json
{"key": "value"}
```
````

Strip the fencing before parsing:

```python
text = response.strip()
if text.startswith("```"):
    text = text.split("```")[1]
    if text.startswith("json"):
        text = text[4:]
data = json.loads(text.strip())
```

Valid JSON can still lack a field, and then `data["severity"]` stops your program with a `KeyError`. So check the fields right after parsing:

```python
required = ["threat_type", "technique_id", "severity", "confidence", "summary"]
missing = [field for field in required if field not in data]
if missing:
    raise ValueError(f"missing field(s): {', '.join(missing)}")
```

A complete record can still hold a wrong answer. Before you use it, check that `severity` is one of the four values and that the technique ID exists in MITRE ATT&CK. `confidence` is the model's own estimate, not a measured probability.

---

## What each task asks you to do

### Task 1: Get JSON for one log entry

Request structured JSON output for one log entry. Parse it. Print each field.

### Task 2: Process multiple log entries

Loop over 4 log entries. For each, get JSON output, parse it, and build a summary table.

### Task 3: Print a formatted results table

Print all results as an aligned table: `severity | technique_id | confidence | summary`.

### Task 4: Error handling (bonus)

Wrap the JSON parsing in a try/except. If parsing fails or a field is missing, print a warning and the raw response. The lab does this in Steps 4 and 5, where you can test it with `max_tokens=20`, which cuts the JSON off.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
