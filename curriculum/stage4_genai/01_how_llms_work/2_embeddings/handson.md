# Lab: Embeddings

You build the table that gives each of the 20 tokens its own row of four numbers, and you look up single words in it. The script needs NumPy. The lab of the next step, Comparing Embeddings, continues with the same file.

## Step 1: Create the script and the vocabulary

Create a file called `02_embeddings.py`. The vocabulary is the one from the tokenisation lab. It is repeated here, so that this script runs on its own:

```python
import numpy as np

vocab = {
    "<UNK>": 0, "the": 1, "network": 2, "connection": 3, "is": 4,
    "suspicious": 5, "malicious": 6, "benign": 7, "port": 8, "scan": 9,
    "firewall": 10, "blocked": 11, "allowed": 12, "traffic": 13, "alert": 14,
    "endpoint": 15, "detected": 16, "attack": 17, "normal": 18, "<EOS>": 19,
}
```

## Step 2: Build the table

Each row belongs to the token with that ID: row 6 is "malicious". The four columns stand roughly for threat, network, action (above zero for allowed, below zero for blocked) and detection.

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

```text
Embedding matrix shape: (20, 4)
```

The shape must be `(20, 4)`: one row for each token, four numbers in each row. If you see `(20,)` or an error about the shape, one row has a number too few or a comma is missing.

> **Note:** The values are written by hand. A real model learns its table during training, has thousands of columns, and none of them has a name.

## Step 3: Look up words

`get_embedding` turns the word into its ID and then takes that row. It is all that the first layer of an LLM does. An unknown word gets row 0, which holds only zeros.

```python
def get_embedding(word):
    token_id = vocab.get(word, 0)
    return embeddings[token_id]

print("\nWord embeddings:")
for word in ["malicious", "benign", "attack"]:
    vec = get_embedding(word)
    print(f"  {word:<10}: {vec}")
```

```text
Word embeddings:
  malicious : [ 0.9   0.25 -0.5   0.65]
  benign    : [-0.7  0.1  0.6 -0.3]
  attack    : [ 0.95  0.4  -0.3   0.5 ]
```

Compare the rows by eye. "malicious" and "attack" have the same signs and similar sizes. "benign" is negative where "malicious" is positive, and the reverse, except in the network column.

## Check your work

Your file now does tasks 1 and 2 of the finished script, which also prints a heading above each task.

Before you go on, pick two words that you expect to be close, for example "port" and "traffic". Look at their rows in the table and judge how similar they are. In the next lab a formula gives you the score, and you can see how good your eye was.
