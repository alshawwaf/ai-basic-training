# Structured JSON Output

A good paragraph about a brute-force attack helps an analyst. A SIEM, a ticket system or a playbook cannot do anything with it. When a program reads the answer, ask the model for JSON with fixed fields, and check it before you use it.

## From a paragraph to a record

Here is one finding in two forms. First as prose:

```text
The log entry indicates a brute-force attack. The severity is high because there
were 198 failed attempts in 60 seconds. I recommend blocking the IP immediately.
```

And as JSON, with example values:

```json
{
  "threat_type": "brute_force",
  "technique_id": "T1110",
  "severity": "High",
  "confidence": 0.92,
  "summary": "198 failed logins in 60 seconds point to a brute-force attack."
}
```

To read the severity from the first form, your code would have to understand English. From the second it reads `data["severity"]`. The picture shows the path: the model is the only step whose result you cannot predict, and all the code after it is ordinary Python.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_json_pipeline.png" alt="Four boxes joined by arrows. Log entry: 198 failed logins in 60 seconds from 45.33.32.156. LLM call: a system prompt that asks for JSON only, plus the user's log. json.loads: a dict with threat_type, severity and more. Downstream: SIEM, ticket or SOAR playbook.">
  <div class="vis-caption">The path of one log entry. The model turns text into fields, and your code decides whether the fields may go on to the next system.</div>
</div>

## Ask for it, or enforce it

The lab uses the simple way: the system prompt describes the format.

```text
You are a log classification API.
Respond ONLY with valid JSON. No prose, no markdown code blocks.
Return exactly these fields:
  threat_type: string
  severity: one of "Critical", "High", "Medium", "Low"
  ...
```

This works most of the time, but it is a request and not a guarantee. When a pipeline depends on the format, use the provider's structured outputs. You hand over a JSON schema, and the model can then write only what fits it. [Claude](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs), [Gemini](https://aistudio.google.com/docs/structured-output) and [Ollama](https://docs.ollama.com/capabilities/structured-outputs) all offer this. Keep the error handling in both cases, because a refusal or the token limit can still end an answer early.

## Four ways an answer goes wrong

| What arrives | What happens without a check | The check |
|:--|:--|:--|
| JSON inside a Markdown code fence | `json.loads()` raises an error | Remove the fence first |
| JSON cut off by `max_tokens` | `json.loads()` raises an error | Catch it, keep the raw text |
| Valid JSON without `severity` | A `KeyError` somewhere later | Compare with a list of required fields |
| `"severity": "Very High"` | No rule matches, and nobody notices | Compare with the allowed values |

The order matters: format first, then fields, then values. The first two problems are loud, because your program stops at once. The third stops it too, but later and far from the cause. The last one is silent, and that makes it the worst of the four. The check for missing fields takes three lines:

```python
missing = [field for field in REQUIRED_FIELDS if field not in data]
if missing:
    raise ValueError(f"missing field(s): {', '.join(missing)}")
```

## Correct form, wrong content

An answer can pass every check and still be wrong. Send a line of random characters, and the model may return a tidy record with a technique ID and a confidence of 0.85. It was asked for JSON, so it fills in the fields.

Two habits help. Offer a way out in the prompt, such as `"none"` for the technique ID, so that the model does not have to invent one. And do not read `confidence` as a probability. The model writes that number the same way it writes any other word. The scores of the classifiers in stage 1 were computed from counts or weights; this one is an estimate in text form.

> **Security angle:** Think about what the record triggers. A wrong ticket costs an analyst five minutes. A wrong block rule can cut off a customer, and an attacker who controls the log text may even choose which address gets blocked. Let the model's record enrich an alert or open a ticket, and ask for a person's approval before anything is blocked, deleted or isolated.

<!-- keeps the two boxes apart -->

> **Takeaway:** JSON makes an answer readable for a machine, not correct. Check the format, the fields and the values, and let a person approve what is hard to undo.
