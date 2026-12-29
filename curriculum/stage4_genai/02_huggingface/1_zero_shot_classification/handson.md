# Lab — Exercise 1: Zero-Shot Classification

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 0: Install the required packages

If you haven't already, activate your virtual environment and install the libraries used throughout Stage 4:

```bash
pip install transformers sentence-transformers anthropic openai google-genai ollama
```

> You only need to do this once. If you have already installed these packages, skip to Step 1.

---

## Step 1: Create your script file

Create a new file called `01_zero_shot_classification.py` in this folder.

> The first run downloads the model, 1.63 GB. Later runs load it from the local cache at `~/.cache/huggingface/`.

---

## Step 2: Add the imports and data

The `pipeline` function from the `transformers` library wraps the entire model behind a single callable. The log entries and labels are defined here so you can see at a glance what you are classifying.

```python
from transformers import pipeline

LOGS = [
    "Outbound LDAP connection to 185.219.47.33 immediately after encoded PowerShell execution on WORKSTATION-042",
    "User jsmith authenticated successfully from 10.0.1.50 at 09:15 — normal working hours",
    "nmap -sS -O scan detected from 10.0.1.200 targeting subnet 10.0.2.0/24",
    "Firewall rule updated by admin: allow port 443 outbound for all endpoints",
    "CPU utilisation 99% on DB-01 sustained for 45 minutes — no scheduled job running",
]

CANDIDATE_LABELS = ["malicious activity", "normal traffic", "configuration change", "system anomaly"]
```

---

## Step 3: Load the zero-shot classification pipeline

This single call downloads (first time) or loads (subsequent runs) the `facebook/bart-large-mnli` model, which was trained on Natural Language Inference and can assess how well any label fits any input text.

Add this to your file:

```python
classifier = pipeline("zero-shot-classification",
                      model="facebook/bart-large-mnli")

print("Model loaded. Ready to classify security logs.")
```

Run your file. You should see:

```text
Model loaded. Ready to classify security logs.
```

The library also shows progress bars, and during the download it warns that `HF_TOKEN` is not set. You do not need a token for this lab.

---

## Step 4: Classify one log entry

`result["labels"]` and `result["scores"]` are sorted by confidence descending, so index 0 is always the top prediction.

```python
result = classifier(LOGS[0], candidate_labels=CANDIDATE_LABELS)
print(f"\nLog: {LOGS[0][:70]}...")
print(f"Top label: {result['labels'][0]} ({result['scores'][0]:.4f})")
for label, score in zip(result["labels"], result["scores"]):
    print(f"  {label:<25} {score:.4f}")
```

Run your file. You should see:

```text
Log: Outbound LDAP connection to 185.219.47.33 immediately after encoded Po...
Top label: system anomaly (0.3562)
  system anomaly            0.3562
  configuration change      0.3262
  malicious activity        0.2379
  normal traffic            0.0797
```

The top label is wrong. An analyst reads encoded PowerShell followed by LDAP to an outside address as an attack, but the model puts `malicious activity` third. The scores show how unsure it is: with four labels, a blind guess gives each one 0.25.

---

## Step 5: Classify all 5 log entries

Looping over all logs with `enumerate` gives you a 1-based index for the output. The last call runs Log 1 once more, with two words in front that say what it is.

```python
print("\nClassifying all logs:")
for i, log in enumerate(LOGS, 1):
    result = classifier(log, candidate_labels=CANDIDATE_LABELS)
    print(f"Log {i}: {log[:65]}...")
    print(f"  -> {result['labels'][0]} ({result['scores'][0]:.4f})")

# The same event as Log 1, but now the text names the attack
result = classifier("Attack detected: " + LOGS[0], candidate_labels=CANDIDATE_LABELS)
print("Log 1 with 'Attack detected:' in front:")
print(f"  -> {result['labels'][0]} ({result['scores'][0]:.4f})")
```

Output:

```text
Classifying all logs:
Log 1: Outbound LDAP connection to 185.219.47.33 immediately after encod...
  -> system anomaly (0.3562)
Log 2: User jsmith authenticated successfully from 10.0.1.50 at 09:15 — ...
  -> normal traffic (0.7820)
Log 3: nmap -sS -O scan detected from 10.0.1.200 targeting subnet 10.0.2...
  -> configuration change (0.3508)
Log 4: Firewall rule updated by admin: allow port 443 outbound for all e...
  -> configuration change (0.9877)
Log 5: CPU utilisation 99% on DB-01 sustained for 45 minutes — no schedu...
  -> system anomaly (0.4836)
Log 1 with 'Attack detected:' in front:
  -> malicious activity (0.9598)
```

Logs 2, 4 and 5 are right. Logs 1 and 3 are wrong, and those two are the attacks. Then two extra words turn the same event from `system anomaly` into `malicious activity` with a score of 0.96.

The model compares the words of the log with the words of the label. It does not add what a security analyst knows about encoded PowerShell or an nmap scan. So check a zero-shot model on logs you have already labelled before you trust its answers.

---

## Step 6: Multi-label mode (bonus)

With `multi_label=True` each label is scored on its own, so the scores no longer sum to 1. This is useful when a log entry could fit several labels, or none of them. The code scores Log 5 both ways so you can compare.

```python
print("\nSingle-label classification for Log 5 (CPU spike):")
result_sl = classifier(LOGS[4], candidate_labels=CANDIDATE_LABELS)
for label, score in zip(result_sl["labels"], result_sl["scores"]):
    print(f"  {label:<25} {score:.4f}")
print(f"  {'Sum':<25} {sum(result_sl['scores']):.4f}")

print("\nMulti-label classification for Log 5 (CPU spike):")
result_ml = classifier(LOGS[4], candidate_labels=CANDIDATE_LABELS, multi_label=True)
for label, score in zip(result_ml["labels"], result_ml["scores"]):
    print(f"  {label:<25} {score:.4f}")
print(f"  {'Sum':<25} {sum(result_ml['scores']):.4f}")

print("\n--- Exercise 1 complete. Move to 02_sentence_embeddings.py ---")
```

Run your file. You should see:

```text
Single-label classification for Log 5 (CPU spike):
  system anomaly            0.4836
  normal traffic            0.3627
  configuration change      0.1146
  malicious activity        0.0391
  Sum                       1.0000

Multi-label classification for Log 5 (CPU spike):
  system anomaly            0.3645
  normal traffic            0.0484
  configuration change      0.0238
  malicious activity        0.0033
  Sum                       0.4401

--- Exercise 1 complete. Move to 02_sentence_embeddings.py ---
```

Single-label mode has to share out 1.0 between the labels, so `normal traffic` gets 0.3627 even though the log does not describe normal traffic. Scored on its own it drops to 0.0484. The top label is the same in both modes, and in multi-label mode it reaches only 0.3645: none of the four fits well.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_zero_shot_classification.py](solution_zero_shot_classification.py). The solution uses the same logs and labels and prints the same scores, with some extra lines of layout.

The sample outputs in this lab come from a real run of the lab code. On another computer the last digit of a score can differ.

Three right out of five is a small sample. The same call on 30 labelled log lines, these five and 25 more, got 18 right: all 6 configuration changes and all 7 system anomalies, but only 4 of 10 attacks and 1 of 7 normal events. The lecture lists all 30 lines with the answers. The 4 attacks it caught all contain a telling word: "attack", "ransomware", "mimikatz" or "injection".

Label wording matters too. Swap in `cyber attack`, `routine activity`, `configuration change` and `performance problem`, and all five logs in this lab come out right. On the 30 log lines that wording got 21 right instead of 18. That is better, but five logs alone would have made it look perfect.

**Next step**

- [Exercise 2: Sentence Embeddings](../2_sentence_embeddings/lecture.md)
- Back to the [lesson index](../README.md)
