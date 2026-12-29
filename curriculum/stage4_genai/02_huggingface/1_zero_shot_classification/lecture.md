# Zero-Shot Classification

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_zero_shot_classification.py](solution_zero_shot_classification.py).

---

## What you will learn

- What zero-shot classification is and why it matters for security
- How the HuggingFace pipeline API works in one line of code
- How to classify text with candidate labels defined at inference time
- The limitations of zero-shot vs fine-tuned models

---

## Concept: Zero-shot classification

Traditional classification requires labelled training data for each class. Zero-shot classification lets you define the classes when you call the model, with no training:

```python
from transformers import pipeline

classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

result = classifier(
    "Brute force SSH attack detected: 5000 failed logins from 45.33.32.156 in 2 minutes",
    candidate_labels=["malicious activity", "normal traffic", "configuration change"]
)

# result["labels"][0] → "malicious activity"
# result["scores"][0] → 0.9868
```

The model was not trained on your labels. It uses its general understanding of language to assess how well each label fits the input text.

**Zero-shot classification — pipeline at a glance**

| Stage                   | What it is                                              | Example value                                                                          |
|:------------------------|:--------------------------------------------------------|:---------------------------------------------------------------------------------------|
| **1. Input text**       | the document you want to classify                       | `"Brute force SSH attack detected: 5000 failed logins from 45.33.32.156 in 2 minutes"` |
| **2. Candidate labels** | the classes you invent at inference time                | `["malicious activity", "normal traffic", "configuration change"]`                     |
| **3. NLI scoring**      | BART-large-MNLI asks "does the text entail each label?" | one entailment score per label                                                         |
| **4. Result**           | labels ranked by entailment score                       | see the picture                                                                        |

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_zeroshot_pipeline.png" alt="A pipeline diagram. Left grey 'INPUT TEXT' box: 'Brute force SSH attack detected: 5000 failed logins from 45.33.32.156 in 2 minutes'. Below it an orange 'CANDIDATE LABELS' box lists three labels invented at inference time: malicious activity, normal traffic, configuration change. Both lead to a cyan 'BART-large MNLI' box that asks 'for each label, does the text entail it?'. An arrow leads to a green 'RANKED RESULT' box: malicious activity 0.9868 (the winner), configuration change 0.0088, normal traffic 0.0045.">
  <div class="vis-caption">The full zero-shot pipeline with real scores. The labels are invented when you call the model. It was never trained on them. The model asks "does this text entail this label?" once per label, and the pipeline turns the answers into scores.</div>
</div>

---

## Concept: How it works: natural language inference

Zero-shot classification uses **Natural Language Inference (NLI)**. An NLI model gets two sentences, a premise and a hypothesis, and says whether the second one follows from the first. The pipeline takes your text as the premise and builds the hypothesis from the label with the sentence `This example is {label}.`

```text
Premise:    "Brute force SSH attack detected: 5000 failed logins from 45.33.32.156 in 2 minutes"
Hypothesis: "This example is malicious activity."
→ Model predicts: ENTAILMENT (0.80) / NEUTRAL (0.20) / CONTRADICTION (0.00)
```

This works because NLI models were trained to judge whether one statement follows from another.

**NLI scoring: what the model computes for each label**

| Label                    | Entailment (follows) | Neutral (may be) | Contradiction (does not fit) | Final score |
|:-------------------------|---------------------:|-----------------:|-----------------------------:|------------:|
| **malicious activity**   |               0.7989 |           0.1965 |                       0.0046 |      0.9868 |
| **configuration change** |               0.0056 |           0.1043 |                       0.8902 |      0.0088 |
| **normal traffic**       |               0.0002 |           0.0012 |                       0.9986 |      0.0045 |

The pipeline runs this step once per candidate label. Then it makes the final scores, in one of two ways:

- **Single-label mode** (the default) compares the entailment of the labels with each other and makes the scores sum to 1. The final score says how much better a label fits than the other labels. It does not say that the label fits well.
- **Multi-label mode** (`multi_label=True`) looks at one label at a time and compares its entailment with its contradiction. The scores do not sum to 1, and all of them can be low.

---

## Concept: Security use cases

| Task               | Candidate labels                                                      |
|:-------------------|:----------------------------------------------------------------------|
| Log triage         | ["attack", "normal", "error", "maintenance"]                          |
| Phishing detection | ["phishing", "legitimate", "spam"]                                    |
| Malware family     | ["ransomware", "trojan", "adware", "spyware", "worm"]                 |
| Incident severity  | ["critical", "high", "medium", "low", "informational"]                |
| MITRE tactic       | ["initial access", "lateral movement", "persistence", "exfiltration"] |

You can type any labels you like, but that does not mean the model can tell them apart. Here is what `facebook/bart-large-mnli` did with 10 short texts per task, written for this page:

| Task               | Right   | One wrong answer                                                                                             |
|:-------------------|:--------|:-------------------------------------------------------------------------------------------------------------|
| Log triage         | 8 of 10 | "User mlopez logged in through the corporate VPN at 08:55" → attack (0.3999)                                 |
| Phishing detection | 4 of 10 | "Your bank account is locked. Confirm your password and card number on this page now." → legitimate (0.5265) |
| Malware family     | 6 of 10 | "Files now end in .locked and a note asks for money." → worm (0.5418)                                        |
| Incident severity  | 3 of 10 | "Nightly backup finished successfully" → high (0.3434)                                                       |
| MITRE tactic       | 3 of 10 | "User clicked a link in a phishing email and entered a password" → lateral movement (0.4559)                 |

The model always picks one of your labels, even when it cannot tell them apart. Only a test on examples that you have labelled yourself shows which label sets work.

---

## Concept: The limits of zero-shot

The model reads the words of the text. It does not know what an event means on a real network. The table shows six attack events, classified with the four labels of the lab. First the plain log line, then the same line with the name of the attack in front, for example "Ransomware attack detected: README_DECRYPT.txt created in 412 folders on FS-02".

| Event in the log                                              | Plain log line                | With the attack named in front |
|:--------------------------------------------------------------|:------------------------------|:-------------------------------|
| 5000 failed logins from 45.33.32.156 in 2 minutes             | system anomaly (0.5646)       | malicious activity (0.9650)    |
| LSASS memory read by an unsigned process on DC-01             | system anomaly (0.5942)       | malicious activity (0.9892)    |
| README_DECRYPT.txt created in 412 folders on FS-02            | configuration change (0.7715) | malicious activity (0.9906)    |
| SYN packets sent to 1024 ports on 10.0.2.15 from 10.0.1.200   | configuration change (0.5663) | malicious activity (0.9780)    |
| Word started cmd.exe and downloaded a file from a rare domain | system anomaly (0.6607)       | malicious activity (0.9878)    |
| 4 GB sent to a file sharing site from HR-LAPTOP-3 at 02:40    | configuration change (0.3884) | malicious activity (0.9761)    |

Every plain line gets a wrong label. Every line that names the attack gets the right one. So zero-shot works best on text that already says what happened, such as an alert title. On raw log lines you cannot rely on it.

Can other label words fix this? Here is a test with 30 labelled log lines, 10 attacks and 20 other events:

| Labels                                                                    | Right    | Attacks found | Other events called an attack |
|:--------------------------------------------------------------------------|:---------|:--------------|:------------------------------|
| malicious activity, normal traffic, configuration change, system anomaly  | 18 of 30 | 4 of 10       | 0 of 20                       |
| cyber attack, routine activity, configuration change, performance problem | 21 of 30 | 6 of 10       | 0 of 20                       |
| attack, normal, error, maintenance                                        | 21 of 30 | 10 of 10      | 6 of 20                       |
| bad, good, changed, broken                                                | 11 of 30 | 1 of 10       | 1 of 20                       |

**The 30 log lines and the answers with the lab labels**

| What it is     | Log line                                                                                                    | Answer of the model           | Right |
|:---------------|:------------------------------------------------------------------------------------------------------------|:------------------------------|:------|
| attack         | Outbound LDAP connection to 185.219.47.33 immediately after encoded PowerShell execution on WORKSTATION-042 | system anomaly (0.3562)       | no    |
| attack         | nmap -sS -O scan detected from 10.0.1.200 targeting subnet 10.0.2.0/24                                      | configuration change (0.3508) | no    |
| attack         | Brute force SSH attack detected: 5000 failed logins from 45.33.32.156 in 2 minutes                          | malicious activity (0.9650)   | yes   |
| attack         | LSASS memory read by an unsigned process on DC-01                                                           | system anomaly (0.5942)       | no    |
| attack         | Ransomware note README_DECRYPT.txt created in 412 folders on FS-02                                          | malicious activity (0.9780)   | yes   |
| attack         | DNS queries with long random subdomains sent every 60 seconds from LAPTOP-17 to a new domain                | configuration change (0.6316) | no    |
| attack         | mimikatz.exe executed by user svc_backup on SRV-APP-03                                                      | malicious activity (0.4195)   | yes   |
| attack         | User opened invoice.docm, Word started cmd.exe and downloaded a file from a rare domain                     | system anomaly (0.5234)       | no    |
| attack         | SQL injection attempt blocked on /login.php from 91.240.118.12                                              | malicious activity (0.8886)   | yes   |
| attack         | New local administrator account created at 03:12 on 14 workstations by a disabled user                      | configuration change (0.8047) | no    |
| normal         | User jsmith authenticated successfully from 10.0.1.50 at 09:15 — normal working hours                       | normal traffic (0.7820)       | yes   |
| normal         | Web browser on LAPTOP-09 connected to www.office.com over HTTPS                                             | configuration change (0.4913) | no    |
| normal         | Nightly backup of FS-01 finished successfully in 42 minutes                                                 | configuration change (0.6940) | no    |
| normal         | DHCP lease renewed for printer PRN-3F-02                                                                    | configuration change (0.8653) | no    |
| normal         | User mlopez logged in through the corporate VPN from Madrid at 08:55                                        | configuration change (0.4397) | no    |
| normal         | Scheduled antivirus scan completed on 220 endpoints with no detections                                      | system anomaly (0.4166)       | no    |
| normal         | Outlook client synchronised mailbox for user agreen                                                         | configuration change (0.6996) | no    |
| config change  | Firewall rule updated by admin: allow port 443 outbound for all endpoints                                   | configuration change (0.9877) | yes   |
| config change  | VLAN 30 renamed to GUEST-WIFI on switch SW-CORE-1 by netadmin                                               | configuration change (0.9671) | yes   |
| config change  | Group Policy 'Password length' changed from 8 to 14 characters by user itadmin                              | configuration change (0.9671) | yes   |
| config change  | NAT rule 17 deleted from gateway GW-EDGE by admin kpatel                                                    | configuration change (0.8696) | yes   |
| config change  | DNS server address on DHCP scope 10.0.4.0 changed to 10.0.0.53                                              | configuration change (0.8843) | yes   |
| config change  | Threat Prevention policy installed on gateway GW-DMZ by admin rwong                                         | configuration change (0.9413) | yes   |
| system problem | CPU utilisation 99% on DB-01 sustained for 45 minutes — no scheduled job running                            | system anomaly (0.4836)       | yes   |
| system problem | Disk usage on LOG-02 reached 97% and is still growing                                                       | system anomaly (0.5321)       | yes   |
| system problem | Service sshd restarted 14 times in 10 minutes on WEB-04                                                     | system anomaly (0.5567)       | yes   |
| system problem | Memory leak suspected: java process on APP-07 grew from 2 GB to 30 GB overnight                             | system anomaly (0.6261)       | yes   |
| system problem | Clock on DC-02 drifted 9 minutes from the NTP server                                                        | system anomaly (0.6260)       | yes   |
| system problem | Gateway cluster member GW-B lost its sync interface and failed over                                         | system anomaly (0.6881)       | yes   |
| system problem | Database replication lag on DB-02 rose to 3 hours                                                           | system anomaly (0.5126)       | yes   |

The words of the labels decide which mistakes you get. The third set finds every attack, but it also calls 6 other events an attack. New words do not repair the model: out of 96 combinations of such labels, the best one got 23 of the 30 lines right.

A fine-tuned model learns from your own examples:

|                            | Zero-shot                     | Fine-tuned                                     |
|:---------------------------|:------------------------------|:-----------------------------------------------|
| **Labelled data to start** | none                          | many examples of every class                   |
| **To change the labels**   | edit the list                 | label new examples and train again             |
| **What it knows**          | the everyday meaning of words | also what your examples taught it              |
| **Before you trust it**    | test it on labelled logs      | test it on labelled logs it was not trained on |

Both need labelled logs for the last row. A model that you do not train still has to be checked.

---

## What each task asks you to do

### Task 1: Load the pipeline

Load `facebook/bart-large-mnli` as a `zero-shot-classification` pipeline. Print a confirmation.

### Task 2: Classify one log entry

Classify one security log entry with 4 candidate labels. Print the top label and its score, then the scores of all labels.

### Task 3: Classify 5 log entries

Loop over 5 log entries. For each, print the truncated log, top label, and confidence. Check which labels are right.

### Task 4: Multi-label mode (bonus)

Use `multi_label=True` to allow multiple labels simultaneously. Compare scores with single-label mode.

---

## Common mistakes

- **`OSError: We couldn't connect to 'https://huggingface.co' to load the files`**: You need internet for the first download. After that, models are cached locally at `~/.cache/huggingface/`.
- **Download too slow**: Use the lighter model `model="valhalla/distilbart-mnli-12-1"`, 890 MB instead of 1.63 GB. On the NLI benchmark MNLI its author measured 87.08% accuracy, against 89.9% for the large model ([model card](https://huggingface.co/valhalla/distilbart-mnli-12-1)). On the 30 log lines above, with the labels of the lab, it was no worse: 20 right, the large model 18. The scores will differ from the ones in the lab.
- **Results seem wrong**: They may be wrong, so check them on labelled logs. Then try other label words and check again. Vague labels such as "bad" and "good" did worst in the test above.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
