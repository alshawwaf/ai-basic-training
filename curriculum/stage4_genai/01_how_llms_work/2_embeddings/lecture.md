# Embeddings: Tokens as Vectors

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_embeddings.py](solution_embeddings.py).

---

## What you will learn

- How token IDs are converted to dense vectors (embeddings)
- Why similar words have similar vectors in a trained model
- How cosine similarity measures semantic distance
- How embeddings represent meaning geometrically

---

## Concept: The embedding matrix

An LLM's first layer is an embedding matrix of shape `(vocab_size, embedding_dim)`. Each row is the embedding vector for one token:

```text
vocab_size    = 20
embedding_dim = 4     (real models use 768, 1024, 4096 and so on)

Embedding matrix (20 × 4):
  token 0 (<UNK>):       [ 0.00,  0.00,  0.00,  0.00]
  token 1 (the):         [-0.06, -0.01, -0.01,  0.07]
  token 2 (network):     [ 0.20,  0.90,  0.10,  0.30]
  token 5 (suspicious):  [ 0.85,  0.30, -0.40,  0.70]   ← close to "malicious"
  token 6 (malicious):   [ 0.90,  0.25, -0.50,  0.65]   ← close to "suspicious"
```

These are the values you use in the lab. They are written by hand. A real model learns its matrix during training.

Words that appear in similar contexts get similar vectors after training. This is the **distributional hypothesis** — meaning is defined by context.

**Token ID → Embedding Lookup** (Embedding Matrix: 20 x 4)

| Token ID | Word         | Dim 0 | Dim 1 | Dim 2 | Dim 3 |
|---------:|:-------------|------:|------:|------:|------:|
|        1 | "the"        | -0.06 | -0.01 | -0.01 |  0.07 |
|        2 | "network"    |  0.20 |  0.90 |  0.10 |  0.30 |
|        5 | "suspicious" |  0.85 |  0.30 | -0.40 |  0.70 |
|        6 | "malicious"  |  0.90 |  0.25 | -0.50 |  0.65 |

> Notice: "suspicious" and "malicious" have very close vectors, while "network" points somewhere else. Similar meaning produces similar embeddings.

---

## Concept: Cosine similarity

To measure how similar two vectors are, use cosine similarity:

```text
cosine_similarity(A, B) = (A · B) / (|A| × |B|)

Range: -1 (opposite) → 0 (unrelated) → +1 (identical direction)
```

```python
def cosine_sim(a, b):
    # the tiny 1e-8 avoids a division by zero when a vector is all zeros
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8)
```

**The clusters in the lab's toy matrix:**

| Cluster        | Words                                        | Cosine similarity                                          |
|:---------------|:---------------------------------------------|:-----------------------------------------------------------|
| Threat terms   | malicious, suspicious, attack                | 0.97 to 0.99 with each other                               |
| Network terms  | network, connection, port, firewall, traffic | 0.83 to 1.00 with each other, 0.25 to 0.58 to threat terms |
| Harmless terms | benign, normal                               | 0.98 with each other, -0.72 to -0.91 to threat terms       |
| Function words | the, is                                      | 1.00 with each other, -0.21 to 0.21 to all other words     |

### What a real model gives

The toy values are extreme on purpose. The next two pictures use `all-MiniLM-L6-v2`, the embedding model of Lesson 4.2, which turns any word or sentence into 384 numbers:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_embedding_space.png" alt="A 2D scatter plot titled 'Real sentence-transformer embeddings, PCA to 2D' with 18 words coloured by category. Red threat words (malicious, suspicious, attack, breach, exploit) lie at the top right of the middle, cyan network words (firewall, router, packet, traffic, port) at the left, grey function words (the, a, of, and) at the right, and green food words (apple, pizza, bread, coffee) at the bottom.">
  <div class="vis-caption">Eighteen words in a real embedding model, flattened to two dimensions with PCA. Nobody gave the model these four groups. It learned from text that "malicious" and "suspicious" belong together, that "firewall" and "router" belong together, and that food is something else.</div>
</div>

The picture keeps only 25% of the variance in the 384 numbers, so the scores say more than the distances you see. Some measured scores:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_cosine_pairs.png" alt="A horizontal bar chart of nine cosine similarities from all-MiniLM-L6-v2. Related words in green: virus and malware 0.74, malware and ransomware 0.71, malware and malicious 0.70, detected and identified 0.56, malicious and suspicious 0.55. Opposites in orange: malicious and benign 0.40. Unrelated words in grey: malicious and the 0.32, detected and pizza 0.21, malware and pizza 0.18.">
  <div class="vis-caption">Nine measured pairs from the same model. Related words score highest, but no pair comes close to 1.</div>
</div>

Two things differ from the toy matrix:

- **Related words usually score higher than unrelated ones, but rarely close to 1.** Twelve related pairs tested for this lesson scored 0.32 to 0.79, and twelve unrelated pairs 0.13 to 0.32. Compare scores with each other instead of expecting a fixed value such as 0.95.
- **Opposites are not at -1.** "malicious" and "benign" appear in the same kind of sentences, so in a real model their vectors point partly the same way. All ten pairs of opposites tested scored between 0.40 and 0.71.

---

## Concept: Why this matters for security ML

In security NLP tasks (log classification, phishing detection, threat intel):

- A model sees `"detected"` and `"identified"` as different tokens
- But their embeddings are close → the model generalises across synonyms
- Fine-tuning on domain-specific text (CVE descriptions, log formats) adjusts the embeddings for security vocabulary

---

## What each task asks you to do

### Task 1: Build a toy embedding matrix

Create a NumPy array of shape `(20, 4)` with pre-defined values provided in the exercise. This represents a "pre-trained" embedding for our toy vocabulary.

### Task 2: Look up embeddings

Write `get_embedding(word)` that converts a word to its ID, then returns the row of the embedding matrix.

### Task 3: Compute cosine similarity

Implement `cosine_sim(a, b)` and use it to compare:

- malicious vs suspicious (should be high)
- malicious vs benign (negative in the toy matrix)
- firewall vs traffic (should be high, both are network words)
- the vs attack (should be much closer to 0)

### Task 4: Find the most similar word (bonus)

For a given query word, compute cosine similarity against all vocabulary words and print the top 5 most similar. Do it for "attack" and for "network" to see the two clusters.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
