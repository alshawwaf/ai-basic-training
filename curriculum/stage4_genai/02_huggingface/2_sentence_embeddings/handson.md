# Lab: Sentence Embeddings

You encode six security sentences, compare every pair, and search them with a question in your own words. You need the package `sentence-transformers`. The model is a 91 MB download at the first run.

## Step 1: Add the sentences

Create the file `02_sentence_embeddings.py` in the folder of this lab. Rows 0, 2 and 4 are attacks, rows 1, 3 and 5 are normal events.

```python
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

SENTENCES = [
    "Outbound connection to C2 server after PowerShell one-liner execution",
    "User authenticated with valid credentials during business hours",
    "Lateral movement detected: SMB login from WORKSTATION-042 to DC-01",
    "Scheduled backup job completed successfully at 02:00",
    "Ransomware encryption activity detected on file server shares",
    "Software update deployed to 150 endpoints via SCCM at 03:00",
]
```

## Step 2: Encode them

One call turns the list into a table with one row of 384 numbers for each sentence:

```python
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(SENTENCES)
print(f"Encoded {len(SENTENCES)} sentences. Shape: {embeddings.shape}")
```

```text
Encoded 6 sentences. Shape: (6, 384)
```

## Step 3: Compare every pair

Make a guess before you run this: will the three attacks score high with each other?

```python
sim_matrix = cosine_similarity(embeddings)

print("\nSimilarity matrix (6x6):")
for i, row in enumerate(sim_matrix):
    print(f"Row {i}: " + " ".join(f"{v:.2f}" for v in row))
```

```text
Similarity matrix (6x6):
Row 0: 1.00 0.11 0.16 0.11 0.07 0.19
Row 1: 0.11 1.00 0.23 0.23 0.03 0.04
Row 2: 0.16 0.23 1.00 0.13 0.20 0.18
Row 3: 0.11 0.23 0.13 1.00 0.12 0.20
Row 4: 0.07 0.03 0.20 0.12 1.00 0.09
Row 5: 0.19 0.04 0.18 0.20 0.09 1.00
```

They do not. The attack pairs score 0.16, 0.07 and 0.20, no higher than the others. The model places a sentence by its topic, and these are six topics.

Look at rows 1 and 2, a normal login and an attacker's login. No other pair scores higher than their 0.23, because both are about a login.

## Step 4: Search with your own words

Encode the question with the same model and rank the sentences by their score:

```python
QUERIES = [
    "Suspicious outbound connection after script execution",
    "patches rolled out to all laptops",
]

for query in QUERIES:
    scores = cosine_similarity(model.encode([query]), embeddings)[0]
    print(f"\nQuery: {query}")
    for rank, i in enumerate(np.argsort(scores)[::-1][:3], 1):
        print(f"  {rank}. ({scores[i]:.4f}) {SENTENCES[i][:65]}")
```

```text
Query: Suspicious outbound connection after script execution
  1. (0.5290) Outbound connection to C2 server after PowerShell one-liner execu
  2. (0.2345) Ransomware encryption activity detected on file server shares
  3. (0.1433) Scheduled backup job completed successfully at 02:00

Query: patches rolled out to all laptops
  1. (0.3234) Software update deployed to 150 endpoints via SCCM at 03:00
  2. (0.1465) Lateral movement detected: SMB login from WORKSTATION-042 to DC-0
  3. (0.0219) Scheduled backup job completed successfully at 02:00
```

Both times the right sentence is first. The query about patches shares only the word "to" with it. The search can also fail: "malware calling home to its controller" describes the C2 sentence, but the ransomware sentence comes first.

## Step 5: Encode in batches (bonus)

The model is faster when it gets many sentences at once. Measure it with 100 sentences:

```python
import time

texts = (SENTENCES * 17)[:100]

start = time.time()
model.encode(texts)
batch_time = time.time() - start

start = time.time()
model.encode(texts, batch_size=1)
single_time = time.time() - start

print(f"\nBatch: {batch_time:.3f}s   One by one: {single_time:.3f}s")
print(f"Speedup: {single_time / batch_time:.1f}x")
```

Your times depend on your computer and on what else it is doing. Two runs for this lesson gave a speedup of 3.2 and of 8.0.

## Check your work

Compare your file with [solution_sentence_embeddings.py](solution_sentence_embeddings.py). It prints the same scores, the list of sentences and the average score of the attack, normal and mixed pairs. The last digit of a score can differ on another computer.
