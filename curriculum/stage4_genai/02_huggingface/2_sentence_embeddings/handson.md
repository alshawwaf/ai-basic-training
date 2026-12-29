# Lab — Exercise 2: Sentence Embeddings

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_sentence_embeddings.py` in this folder.

> Requires: `pip install sentence-transformers`

---

## Step 2: Add the imports and data

`SentenceTransformer` encodes full sentences into fixed-size vectors. `cosine_similarity` from scikit-learn computes pairwise similarity between those vectors.

```python
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

SENTENCES = [
    "Outbound connection to C2 server after PowerShell one-liner execution", # 0 attack
    "User authenticated with valid credentials during business hours", # 1 benign
    "Lateral movement detected: SMB login from WORKSTATION-042 to DC-01", # 2 attack
    "Scheduled backup job completed successfully at 02:00", # 3 benign
    "Ransomware encryption activity detected on file server shares", # 4 attack
    "Software update deployed to 150 endpoints via SCCM at 03:00", # 5 benign
]

QUERY = "Suspicious outbound connection after script execution"
```

---

## Step 3: Load the model and encode all sentences

`all-MiniLM-L6-v2` is a 91 MB download and was trained on more than 1 billion sentence pairs. It turns each sentence into a vector of 384 numbers. Sentences about the same thing get vectors that are close to each other.

Add this to your file:

```python
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(SENTENCES)

print(f"Model: all-MiniLM-L6-v2")
print(f"Encoded {len(SENTENCES)} sentences. Shape: {embeddings.shape}")
```

Run your file. You should see:

```text
Model: all-MiniLM-L6-v2
Encoded 6 sentences. Shape: (6, 384)
```

---

## Step 4: Compute and print the 6×6 similarity matrix

`cosine_similarity` on the full embedding matrix produces a symmetric 6×6 matrix where entry [i][j] is the similarity between sentences i and j. Rows 0, 2 and 4 are attacks. Rows 1, 3 and 5 are benign. Before you run it, make a guess: will the attacks score high with each other?

```python
sim_matrix = cosine_similarity(embeddings)

print("\nSimilarity matrix (6×6):")
for i, row in enumerate(sim_matrix):
    row_str = " ".join(f"{v:.2f}" for v in row)
    print(f"Row {i}: [{row_str}]")
```

Run your file. You should see:

```text
Similarity matrix (6×6):
Row 0: [1.00 0.11 0.16 0.11 0.07 0.19]
Row 1: [0.11 1.00 0.23 0.23 0.03 0.04]
Row 2: [0.16 0.23 1.00 0.13 0.20 0.18]
Row 3: [0.11 0.23 0.13 1.00 0.12 0.20]
Row 4: [0.07 0.03 0.20 0.12 1.00 0.09]
Row 5: [0.19 0.04 0.18 0.20 0.09 1.00]
```

They do not. The three attack pairs score 0.16, 0.07 and 0.20. The three benign pairs score 0.23, 0.04 and 0.20. There is no attack group and no benign group. The model places a sentence by its topic, and these are six different topics, so every pair is low.

Look at rows 1 and 2, a normal login and an attacker's login. They score 0.23, and no other pair scores higher. Both are about a login. A similar vector means a similar topic. It does not tell you whether the event is good or bad.

---

## Step 5: Semantic search — find the most similar sentence to the query

Encoding the query and computing cosine similarity against all sentence embeddings ranks the corpus by relevance. The top match should be the C2/PowerShell entry (row 0) since it is closest in meaning to the query about suspicious outbound connections.

```python
query_emb = model.encode([QUERY])
sims = cosine_similarity(query_emb, embeddings)[0]
ranked = np.argsort(sims)[::-1]

print(f"\nQuery: {QUERY}")
print(f"  1st: {SENTENCES[ranked[0]][:60]}... ({sims[ranked[0]]:.4f})")
print(f"  2nd: {SENTENCES[ranked[1]][:60]}... ({sims[ranked[1]]:.4f})")
```

Run your file. You should see:

```text
Query: Suspicious outbound connection after script execution
  1st: Outbound connection to C2 server after PowerShell one-liner ... (0.5290)
  2nd: Ransomware encryption activity detected on file server share... (0.2345)
```

The right sentence wins with more than twice the score of the next one. The query does not even need the same words: change `QUERY` to "patches rolled out to all laptops" and the software update sentence comes first with 0.3234. It can also go wrong. The query "malware calling home to its controller" describes the C2 sentence, but the ransomware sentence comes first.

The second place is a warning. A search always returns its best matches, even when they do not fit. Lab 3 deals with that.

---

## Step 6: Batch encoding benchmark (bonus)

Batch encoding processes multiple sentences together on the GPU/CPU, which is faster than one-at-a-time encoding because the overhead of each call is shared by the whole batch.

```python
import time

texts_100 = SENTENCES * 16 + SENTENCES[:4] # 100 sentences

start = time.time()
model.encode(texts_100)
batch_time = time.time() - start

start = time.time()
model.encode(texts_100, batch_size=1)
single_time = time.time() - start

speedup = single_time / batch_time
print(f"\nBatch encoding : {batch_time:.3f}s")
print(f"Single encoding: {single_time:.3f}s")
print(f"Batch encoding is {speedup:.1f}x faster")

print("\n--- Exercise 2 complete. Move to 03_semantic_search.py ---")
```

Run your file. One real run printed this:

```text
Batch encoding : 4.810s
Single encoding: 15.223s
Batch encoding is 3.2x faster

--- Exercise 2 complete. Move to 03_semantic_search.py ---
```

Your times will be different. They depend on the computer and on what else it is doing. In more than 30 other runs on the same busy computer the batch was always faster, but by anything from 1.6 to 93 times.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_sentence_embeddings.py](solution_sentence_embeddings.py). The solution uses the same sentences, asks both queries of Step 5 and prints the same scores, with some extra lines of layout.

The sample outputs in this lab come from a real run of the lab code. Your scores should match, but on another computer the last digit can differ. Only the times in Step 6 change from run to run.

**Next step**

- [Exercise 3: Semantic Search over a Security Knowledge Base](../3_semantic_search/lecture.md)
- Back to the [lesson index](../README.md)
