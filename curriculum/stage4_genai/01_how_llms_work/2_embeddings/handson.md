# Lab — Exercise 2: Embeddings: Tokens as Vectors

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_embeddings.py` in this folder.

---

## Step 2: Add the imports and vocabulary

NumPy provides the array and linear algebra operations needed for this exercise. The vocabulary from Exercise 1 is reproduced here so the file runs standalone.

```python
import numpy as np

vocab = {
    "<UNK>": 0, "the": 1, "network": 2, "connection": 3, "is": 4,
    "suspicious": 5, "malicious": 6, "benign": 7, "port": 8, "scan": 9,
    "firewall": 10, "blocked": 11, "allowed": 12, "traffic": 13, "alert": 14,
    "endpoint": 15, "detected": 16, "attack": 17, "normal": 18, "<EOS>": 19,
}
```

---

## Step 3: Build the embedding matrix

Each row in this 20×4 matrix is the embedding vector for one token. The values are hand-crafted for this lab: threat words (malicious, suspicious, attack) cluster together, network words (network, traffic, port, firewall) form a second cluster, and benign/normal point away from the threat words. The four columns stand roughly for threat level, network, allowed or blocked, and detection. In a real model a single number has no such clear meaning.

Add this to your file:

```python
embeddings = np.array([
    [ 0.00,  0.00,  0.00,  0.00], # <UNK>
    [-0.06, -0.01, -0.01,  0.07], # the
    [ 0.20,  0.90,  0.10,  0.30], # network
    [ 0.15,  0.85,  0.20,  0.20], # connection
    [-0.05, -0.01, -0.01,  0.06], # is
    [ 0.85,  0.30, -0.40,  0.70], # suspicious
    [ 0.90,  0.25, -0.50,  0.65], # malicious
    [-0.70,  0.10,  0.60, -0.30], # benign
    [ 0.10,  0.80,  0.30,  0.20], # port
    [ 0.40,  0.70,  0.50,  0.60], # scan
    [ 0.05,  0.85, -0.20,  0.40], # firewall
    [ 0.10,  0.50, -0.60,  0.30], # blocked
    [-0.10,  0.50,  0.60, -0.10], # allowed
    [ 0.15,  0.80,  0.10,  0.25], # traffic
    [ 0.60,  0.40,  0.20,  0.85], # alert
    [ 0.30,  0.50,  0.10,  0.50], # endpoint
    [ 0.50,  0.30,  0.40,  0.80], # detected
    [ 0.95,  0.40, -0.30,  0.50], # attack
    [-0.50,  0.20,  0.50, -0.20], # normal
    [ 0.00,  0.00,  0.00,  0.00], # <EOS>
])

print("Embedding matrix shape:", embeddings.shape)
```

Run your file. You should see:

```text
Embedding matrix shape: (20, 4)
```

---

## Step 4: Look up embeddings for individual words

The `get_embedding` function converts a word to its ID and returns the corresponding row of the embedding matrix.

```python
def get_embedding(word):
    token_id = vocab.get(word, 0)
    return embeddings[token_id]

print("\nWord embeddings:")
for word in ["malicious", "benign", "attack"]:
    vec = get_embedding(word)
    print(f"  {word:<10}: {vec}")
```

Output:

```text
Word embeddings:
  malicious : [ 0.9   0.25 -0.5   0.65]
  benign    : [-0.7  0.1  0.6 -0.3]
  attack    : [ 0.95  0.4  -0.3   0.5 ]
```

---

## Step 5: Compute cosine similarity

Cosine similarity measures the angle between two vectors: +1 means identical direction (same meaning), -1 means opposite, 0 means unrelated. Threat words should score near +1 with each other and clearly below 0 with benign/normal words. The tiny `1e-8` prevents a division by zero for `<UNK>`, whose vector is all zeros.

```python
def cosine_sim(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8)

pairs = [
    ("malicious", "suspicious"),
    ("malicious", "benign"),
    ("firewall", "traffic"),
    ("the", "attack"),
]

print("\nCosine similarities:")
for w1, w2 in pairs:
    score = cosine_sim(get_embedding(w1), get_embedding(w2))
    print(f"  {w1:<10} vs {w2:<10} : {score:.4f}")
```

Run your file. You should see:

```text
Cosine similarities:
  malicious  vs suspicious : 0.9946
  malicious  vs benign     : -0.9080
  firewall   vs traffic    : 0.9308
  the        vs attack     : -0.2082
```

The two pairs that belong together score above 0.9 and the opposites score -0.91. "the" and "attack" have nothing to do with each other, so their score is much closer to 0.

---

## Step 6: Find most similar words (bonus)

This function computes cosine similarity between a query word and every word in the vocabulary, then returns the top N matches. Special tokens and the query itself are excluded.

```python
def most_similar(query_word, top_n=5):
    query_vec = get_embedding(query_word)
    scores = []
    for word, id_ in vocab.items():
        if word in (query_word, "<UNK>", "<EOS>"):
            continue
        score = cosine_sim(query_vec, embeddings[id_])
        scores.append((word, score))
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:top_n]

for query in ["attack", "network"]:
    print(f"\nTop 5 words most similar to '{query}':")
    for rank, (word, score) in enumerate(most_similar(query), 1):
        print(f"  {rank}. {word:<12} {score:.4f}")

print("\n--- Exercise 2 complete. Next: Exercise 3, attention ---")
```

Output:

```text
Top 5 words most similar to 'attack':
  1. suspicious   0.9758
  2. malicious    0.9714
  3. alert        0.8165
  4. endpoint     0.7685
  5. detected     0.6920

Top 5 words most similar to 'network':
  1. traffic      0.9993
  2. connection   0.9884
  3. port         0.9642
  4. firewall     0.9334
  5. endpoint     0.8874

--- Exercise 2 complete. Next: Exercise 3, attention ---
```

The two lists show the two clusters. "attack" has the other two threat words on top and "network" has the network words on top. Only "endpoint" appears in both, because its vector lies between the clusters.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_embeddings.py](solution_embeddings.py). The solution uses the same data and prints the same lines, with a heading above each task.

**Next step**

- [Exercise 3: Attention: Which Words Matter to Which](../3_attention/lecture.md)
- Back to the [lesson index](../README.md)
