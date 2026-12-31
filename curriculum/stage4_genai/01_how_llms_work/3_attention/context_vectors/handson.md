# Lab: Context Vectors

You use the attention weights to mix the five words into one new vector for "blocked", and you print the whole matrix as a grid. This lab continues the file `03_attention.py` from the step Attention. It needs `sentence` and `attention` from there.

## Step 1: Give every word a value vector

The value vector is what a word hands over when another word looks at it. There is one row for each word, with five made-up numbers. A real model computes these rows from the embeddings. Add this to the end of your file:

```python
values = np.array([
    [ 0.10, -0.20, 0.05, 0.10, 0.05], # the
    [ 0.70, 0.60, -0.30, 0.20, 0.10], # firewall
    [ 0.50, 0.40, -0.10, 0.30, 0.20], # blocked
    [ 0.90, 0.75, -0.50, 0.80, 0.40], # malicious
    [ 0.65, 0.55, -0.25, 0.60, 0.30], # connection
])
```

## Step 2: Mix them for "blocked"

`attention[2]` is the row of "blocked". The sign `@` multiplies each value row by its weight and adds up the results:

```python
context_blocked = attention[2] @ values
print(f"\nContext vector for \"blocked\": {np.round(context_blocked, 3)}")

top2_indices = np.argsort(attention[2])[::-1][:2]
contributors = ", ".join(
    f"{sentence[j]} ({attention[2][j]:.2f})" for j in top2_indices)
print(f"Top contributors: {contributors}")
```

```text
Context vector for "blocked": [ 0.726  0.606 -0.334  0.461  0.231]
Top contributors: firewall (0.45), malicious (0.28)
```

`np.argsort` sorts the positions from the lowest to the highest weight. `[::-1]` turns the order round, and `[:2]` keeps the first two.

> **Warning:** The order counts. `values @ attention[2]` also runs, because there happen to be five words and five numbers in each row, but it mixes the wrong things. Your result must start with 0.726.

## Step 3: Print the matrix as a grid (bonus)

A grid shows all the weights at a glance. The labels are cut to five letters, so that the columns stay narrow:

```python
labels = ["the", "firwl", "blckd", "malcs", "cnnct"]
print("\n" + " " * 9 + "  ".join(f"{l:<5}" for l in labels))
for i, lbl in enumerate(labels):
    row_str = "   ".join(f"{v:.2f}" for v in attention[i])
    print(f"{lbl:<6} [ {row_str} ]")

print("\nDone: you read an attention matrix and computed a context vector.")
```

```text
         the    firwl  blckd  malcs  cnnct
the    [ 0.80   0.10   0.05   0.03   0.02 ]
firwl  [ 0.15   0.65   0.10   0.05   0.05 ]
blckd  [ 0.03   0.45   0.00   0.28   0.24 ]
malcs  [ 0.02   0.08   0.12   0.70   0.08 ]
cnnct  [ 0.04   0.12   0.30   0.25   0.29 ]
```

## Check your work

Compare your file with [solution_attention.py](../solution_attention.py). It uses the same data and prints the same results, with a heading above each task.

Then change the row of "blocked" to five equal weights of 0.20 and look at the context vector again. It becomes the plain average of all five words: `[0.57 0.42 -0.22 0.4 0.21]`. "the" now counts as much as "firewall". Undo the change when you have seen it.
