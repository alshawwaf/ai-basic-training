# Lab: Attention

You type in the attention weights of a sentence with five words, check that each row is a valid budget, and find out which word each word looks at most. The script needs NumPy. The lab of the next step, Context Vectors, continues with the same file.

## Step 1: Create the script and the sentence

Create a file called `03_attention.py`:

```python
import numpy as np

sentence = ["the", "firewall", "blocked", "malicious", "connection"]
n = len(sentence)
```

The order matters, because from now on a word is known by its position. "blocked" has position 2, since Python counts from 0.

## Step 2: Build the attention matrix

Each row belongs to the word that looks, and each column to the word it looks at. The weights are written by hand, so that the pattern is easy to see:

```python
attention = np.array([
    [0.80, 0.10, 0.05, 0.03, 0.02], # the
    [0.15, 0.65, 0.10, 0.05, 0.05], # firewall
    [0.03, 0.45, 0.00, 0.28, 0.24], # blocked
    [0.02, 0.08, 0.12, 0.70, 0.08], # malicious
    [0.04, 0.12, 0.30, 0.25, 0.29], # connection
])

print("Attention matrix shape:", attention.shape)
print("Row sums:", attention.sum(axis=1))
```

```text
Attention matrix shape: (5, 5)
Row sums: [1. 1. 1. 1. 1.]
```

`axis=1` adds up each row from left to right. Every sum must be 1, because a word has exactly one budget to spend. If one sum differs, a number in that row has a typing error.

> **Warning:** Do not check with `axis=0`. That adds up the columns, and a column may have any sum. The column of "firewall" gives 1.40, because several words pay attention to it.

## Step 3: Find the strongest link of each word

`np.argmax` returns the position of the highest weight in a row. The list `sentence` turns this position back into a word:

```python
print("\nWhat each word attends to most:")
for i, word in enumerate(sentence):
    j = np.argmax(attention[i])
    score = attention[i][j]
    print(f'  "{word:<10}" -> attends most to: "{sentence[j]:<10}" ({score:.2f})')
```

```text
What each word attends to most:
  "the       " -> attends most to: "the       " (0.80)
  "firewall  " -> attends most to: "firewall  " (0.65)
  "blocked   " -> attends most to: "firewall  " (0.45)
  "malicious " -> attends most to: "malicious " (0.70)
  "connection" -> attends most to: "blocked   " (0.30)
```

Three words look mostly at themselves. "blocked" looks at "firewall", which did the blocking, and "connection" looks at "blocked", which says what happened to it.

"connection" is the undecided one: its three highest weights are 0.30, 0.29 and 0.25. The top word alone would hide this, so always look at the whole row as well.

## Check your work

Your file now does tasks 1 and 2 of the finished script, which also prints a heading above each task.

Before you go on, try one thought: in a model that writes text, no word can look at a later one. Which of the five words would then lose the most weight? Add up what stands to the right of the diagonal in each row. The answer is "blocked", which would lose 0.52.
