# Lab: Zero-Shot Classification

You classify five security log lines with labels of your own, find out which answers are wrong, and change one of them with two extra words. The first run downloads the model, 1.63 GB.

## Step 1: Install the packages

Once for the whole lesson:

```bash
pip install transformers sentence-transformers torch
```

If the download is too slow, use `valhalla/distilbart-mnli-12-1` (890 MB) in step 3. It gives other scores.

## Step 2: Add the logs and the labels

Create the file `01_zero_shot_classification.py` in the folder of this lab:

```python
from transformers import pipeline

LOGS = [
    "Outbound LDAP connection to 185.219.47.33 immediately after "
    "encoded PowerShell execution on WORKSTATION-042",
    "User jsmith authenticated successfully from 10.0.1.50 at 09:15 "
    "— normal working hours",
    "nmap -sS -O scan detected from 10.0.1.200 targeting subnet 10.0.2.0/24",
    "Firewall rule updated by admin: allow port 443 outbound for all endpoints",
    "CPU utilisation 99% on DB-01 sustained for 45 minutes "
    "— no scheduled job running",
]
LABELS = [
    "malicious activity", "normal traffic", "configuration change", "system anomaly",
]
```

## Step 3: Classify one line

The result holds the labels and the scores, best first:

```python
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

result = classifier(LOGS[0], candidate_labels=LABELS)
for label, score in zip(result["labels"], result["scores"]):
    print(f"  {score:.4f}  {label}")
```

```text
  0.3562  system anomaly
  0.3262  configuration change
  0.2379  malicious activity
  0.0797  normal traffic
```

The top label is wrong. An analyst reads encoded PowerShell followed by LDAP to an outside address as an attack. The low scores show how unsure the model is: with four labels, a blind guess gives each one 0.25. A warning about a missing token during the download is harmless.

## Step 4: Classify all five

The last call takes line 1 again and puts two words in front:

```python
for i, log in enumerate(LOGS + ["Attack detected: " + LOGS[0]], 1):
    result = classifier(log, candidate_labels=LABELS)
    print(f"{i}. {log[:46]}... -> {result['labels'][0]} ({result['scores'][0]:.4f})")
```

```text
1. Outbound LDAP connection to 185.219.47.33 imme... -> system anomaly (0.3562)
2. User jsmith authenticated successfully from 10... -> normal traffic (0.7820)
3. nmap -sS -O scan detected from 10.0.1.200 targ... -> configuration change (0.3508)
4. Firewall rule updated by admin: allow port 443... -> configuration change (0.9877)
5. CPU utilisation 99% on DB-01 sustained for 45 ... -> system anomaly (0.4836)
6. Attack detected: Outbound LDAP connection to 1... -> malicious activity (0.9598)
```

Lines 1 and 3 are wrong, and those two are the attacks. Line 6 is the same event as line 1. Two words turned the answer, not the event.

## Step 5: Score each label on its own (bonus)

By default the scores share out 1.0. With `multi_label=True` each label gets a score of its own:

```python
for multi in (False, True):
    result = classifier(LOGS[4], candidate_labels=LABELS, multi_label=multi)
    print(f"\nmulti_label={multi}  sum={sum(result['scores']):.4f}")
    for label, score in zip(result["labels"], result["scores"]):
        print(f"  {score:.4f}  {label}")
```

| Label | Shared (sum 1.00) | On its own (sum 0.44) |
|:--|--:|--:|
| system anomaly | 0.4836 | 0.3645 |
| normal traffic | 0.3627 | 0.0484 |
| configuration change | 0.1146 | 0.0238 |
| malicious activity | 0.0391 | 0.0033 |

The shared mode makes "normal traffic" look likely, only because the four labels must add up to 1. On its own, almost nothing supports it. None of the four fits well.

## Check your work

Compare your file with [solution_zero_shot_classification.py](solution_zero_shot_classification.py). It uses the same lines and labels and prints the same scores, with small bars next to them. The last digit of a score can differ on another computer.
