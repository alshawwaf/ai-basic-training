# Lab: Comparing Embeddings

You write the formula for cosine similarity, compare four pairs of words, and then build a small search that ranks the whole vocabulary. This lab continues the file `02_embeddings.py` from the step Embeddings. It needs the table and the function `get_embedding` from there.

## Step 1: Write the formula

The score depends on the angle between two vectors: 1 for the same direction, 0 for a right angle, -1 for opposite directions. Add this to the end of your file:

```python
def cosine_sim(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8)
```

`np.dot` multiplies the numbers in pairs and adds them up. `np.linalg.norm` is the length of a vector. The tiny `1e-8` prevents a division by zero for `<UNK>`, whose row holds only zeros.

## Step 2: Compare four pairs

Guess the four scores before you run this. Which pair should be highest, and which should be below zero?

```python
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

```text
Cosine similarities:
  malicious  vs suspicious : 0.9946
  malicious  vs benign     : -0.9080
  firewall   vs traffic    : 0.9308
  the        vs attack     : -0.2082
```

The two related pairs score above 0.9 and the opposites -0.91. "the" and "attack" have nothing to do with each other, so their score is much closer to 0. In a real model the spread is smaller: `all-MiniLM-L6-v2` gives the first pair 0.55 and the second 0.40.

## Step 3: Rank the whole vocabulary (bonus)

Search by meaning is the same comparison in a loop. The function compares one word with all others, sorts the scores and returns the best five. It skips the word itself and the two special tokens.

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

print("\nDone: you looked up word vectors and compared them with cosine similarity.")
```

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
```

Each list has its own group on top. Only "endpoint" is in both, because its row lies between the threat words and the network words.

## Check your work

Compare your file with [solution_embeddings.py](../solution_embeddings.py). It uses the same data and prints the same results, with a heading above each task. If a score differs, check the signs in your table first: a missing minus changes a whole row.
