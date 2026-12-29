# Exercise 1 — Zero-Shot Classification
#
# Uses a HuggingFace NLI model to classify security log entries into
# categories you define at inference time -- no training data needed.
# The model generalises from its training on natural language inference.
#
# pip install transformers torch

from transformers import pipeline

# ============================================================
#   TASK 1: Load the zero-shot classification pipeline
# ============================================================
print("=" * 60)
print("  TASK 1: Load the Pipeline")
print("=" * 60)

# facebook/bart-large-mnli is trained on Natural Language Inference (NLI).
# For each label it scores whether a hypothesis ("This example is malicious
# activity.") is entailed by the premise (the log entry). The pipeline turns
# the entailment scores of all labels into numbers that sum to 1.
print("\nLoading facebook/bart-large-mnli (downloads 1.63 GB on first run)...")
classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",
)
print("Pipeline loaded successfully.")


# ============================================================
#   TASK 2: Classify one log entry
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: Classify One Log Entry")
print("=" * 60)

# Four candidate labels -- the model was not trained on these categories
candidate_labels = ["malicious activity", "normal traffic", "configuration change", "system anomaly"]

log_entry = "Outbound LDAP connection to 185.219.47.33 immediately after encoded PowerShell execution on WORKSTATION-042"

result = classifier(log_entry, candidate_labels=candidate_labels, multi_label=False)

print(f"\nLog: {log_entry}")
print(f"Top label: {result['labels'][0]}  (confidence: {result['scores'][0]:.4f})")
print("\nAll labels ranked:")
for label, score in zip(result["labels"], result["scores"]):
    bar = "#" * int(score * 30)
    print(f"  {score:.4f} {bar} {label}")

# The top label is wrong. An analyst reads this log as an attack, but the
# model puts "malicious activity" third, and its top score is only a little
# above the 0.25 that a blind guess between four labels would give.


# ============================================================
#   TASK 3: Classify 5 log entries
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Classify 5 Log Entries")
print("=" * 60)

# The same four labels for every log
labels = candidate_labels

log_entries = [
    "Outbound LDAP connection to 185.219.47.33 immediately after encoded PowerShell execution on WORKSTATION-042",
    "User jsmith authenticated successfully from 10.0.1.50 at 09:15 — normal working hours",
    "nmap -sS -O scan detected from 10.0.1.200 targeting subnet 10.0.2.0/24",
    "Firewall rule updated by admin: allow port 443 outbound for all endpoints",
    "CPU utilisation 99% on DB-01 sustained for 45 minutes — no scheduled job running",
]

print(f"\nClassifying {len(log_entries)} log entries into {len(labels)} categories:\n")
for i, entry in enumerate(log_entries, 1):
    result = classifier(entry, candidate_labels=labels, multi_label=False)
    top_label = result["labels"][0]
    top_score = result["scores"][0]
    print(f"  Log {i}: {entry[:70]}...")
    print(f"    -> {top_label} ({top_score:.4f})")
    # Show top 3 labels
    for label, score in zip(result["labels"][:3], result["scores"][:3]):
        bar = "#" * int(score * 20)
        print(f"       {score:.4f} {bar} {label}")
    print()

# Logs 2, 4 and 5 are right. Logs 1 and 3, the two attacks, are wrong.
# Now name the attack in the text of Log 1 and ask again. The model matches
# words; it does not add what an analyst knows about encoded PowerShell.
result = classifier("Attack detected: " + log_entries[0], candidate_labels=labels, multi_label=False)
print("  Log 1 with 'Attack detected:' in front:")
print(f"    -> {result['labels'][0]} ({result['scores'][0]:.4f})")
print()


# ============================================================
#   TASK 4 (Bonus): Multi-label mode
# ============================================================
print("=" * 60)
print("  TASK 4 (Bonus): Multi-Label Classification")
print("=" * 60)

# multi_label=True: each label is scored independently (entailment against
# contradiction), so a log entry can fit several labels, or none of them.
# In single-label mode, scores sum to 1.0; in multi-label mode they don't.
multi_entry = log_entries[4]

print(f"\nLog: {multi_entry}\n")

single_result = classifier(multi_entry, candidate_labels=labels, multi_label=False)
multi_result = classifier(multi_entry, candidate_labels=labels, multi_label=True)

print("Single-label mode (scores sum to ~1.0):")
for label, score in zip(single_result["labels"], single_result["scores"]):
    print(f"  {score:.4f}  {label}")
print(f"  Sum: {sum(single_result['scores']):.4f}")

print("\nMulti-label mode (each label scored independently):")
for label, score in zip(multi_result["labels"], multi_result["scores"]):
    print(f"  {score:.4f}  {label}")
print(f"  Sum: {sum(multi_result['scores']):.4f}")

print("\nKey difference: single-label mode must share out 1.0, so 'normal traffic'")
print("looks likely. Scored on its own, almost nothing supports it.")

print("\n--- Exercise 1 complete. Move to ../2_sentence_embeddings/solution_sentence_embeddings.py ---")
