# Lab — Exercise 3: Attention: Which Words Matter to Which

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_attention.py` in this folder.

---

## Step 2: Add the imports and sentence

NumPy provides the array operations. The sentence defines the five tokens whose attention relationships you will explore.

```python
import numpy as np

sentence = ["the", "firewall", "blocked", "malicious", "connection"]
n = len(sentence)
```

---

## Step 3: Build the attention matrix

Each row is the attention distribution for one word: how much that word attends to each word in the sentence. The weights are written by hand for this lab, and each row sums to 1.0, as it does after a softmax. For example, "blocked" (row 2) attends most strongly to "firewall" (0.45) because the firewall is what does the blocking.

Add this to your file:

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

Run your file. You should see:

```text
Attention matrix shape: (5, 5)
Row sums: [1. 1. 1. 1. 1.]
```

---

## Step 4: Interpret attention — what does each word attend to most?

For each word, `np.argmax` finds the column with the highest weight, revealing which word that position "looks at" the most when forming its contextual representation.

```python
print("\nWhat each word attends to most:")
for i, word in enumerate(sentence):
    j = np.argmax(attention[i])
    score = attention[i][j]
    print(f'  "{word:<10}" -> attends most to: "{sentence[j]:<10}" ({score:.2f})')
```

Output:

```text
What each word attends to most:
  "the       " -> attends most to: "the       " (0.80)
  "firewall  " -> attends most to: "firewall  " (0.65)
  "blocked   " -> attends most to: "firewall  " (0.45)
  "malicious " -> attends most to: "malicious " (0.70)
  "connection" -> attends most to: "blocked   " (0.30)
```

---

## Step 5: Compute a context vector for "blocked"

The attention output for a position is a weighted sum of value vectors. "Blocked" draws most of its context from "firewall" (0.45) and "malicious" (0.28). That fits the meaning: the firewall does the blocking, and "malicious" describes what gets blocked. `values` has one row per word, and each row holds five made-up numbers.

```python
values = np.array([
    [ 0.10, -0.20, 0.05, 0.10, 0.05], # the
    [ 0.70, 0.60, -0.30, 0.20, 0.10], # firewall
    [ 0.50, 0.40, -0.10, 0.30, 0.20], # blocked
    [ 0.90, 0.75, -0.50, 0.80, 0.40], # malicious
    [ 0.65, 0.55, -0.25, 0.60, 0.30], # connection
])

context_blocked = attention[2] @ values
print(f"\nContext vector for \"blocked\": {np.round(context_blocked, 3)}")

top2_indices = np.argsort(attention[2])[::-1][:2]
contributors = ", ".join(f"{sentence[j]} ({attention[2][j]:.2f})" for j in top2_indices)
print(f"Top contributors: {contributors}")
```

Output:

```text
Context vector for "blocked": [ 0.726  0.606 -0.334  0.461  0.231]
Top contributors: firewall (0.45), malicious (0.28)
```

---

## Step 6: Print the attention matrix as a formatted grid (bonus)

A grid view lets you see the full attention pattern at a glance — which words attend strongly to which others across the entire sequence.

```python
labels = ["the", "firwl", "blckd", "malcs", "cnnct"]
print("\n" + " " * 9 + "  ".join(f"{l:<5}" for l in labels))
for i, lbl in enumerate(labels):
    row_str = "   ".join(f"{v:.2f}" for v in attention[i])
    print(f"{lbl:<6} [ {row_str} ]")

print("\n--- Exercise 3 complete. Next: Lesson 4.2, HuggingFace ---")
```

Output:

```text
         the    firwl  blckd  malcs  cnnct
the    [ 0.80   0.10   0.05   0.03   0.02 ]
firwl  [ 0.15   0.65   0.10   0.05   0.05 ]
blckd  [ 0.03   0.45   0.00   0.28   0.24 ]
malcs  [ 0.02   0.08   0.12   0.70   0.08 ]
cnnct  [ 0.04   0.12   0.30   0.25   0.29 ]

--- Exercise 3 complete. Next: Lesson 4.2, HuggingFace ---
```

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_attention.py](solution_attention.py). The solution uses the same data and prints the same lines, with a heading above each task.

**Next step**

- Back to the [lesson index](../README.md)
