# Attention: Which Words Matter to Which

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_attention.py](solution_attention.py).

---

## What you will learn

- What the attention mechanism does conceptually
- How attention weights are computed (Q, K, V intuition)
- Why attention is the key innovation that makes transformers powerful
- How to interpret an attention matrix

---

## Concept: The problem attention solves

Before attention, RNNs processed sequences word by word. By the time the model reached the end of a long sentence, much of the beginning was "forgotten", because everything had to fit into a [single fixed-length vector](https://arxiv.org/abs/1409.0473).

Attention solves this by letting each position look directly at the other positions, however far away they are:

```text
"The firewall blocked the malicious connection from the suspicious endpoint"

When processing "blocked", attention weights might be:
  the (1):     0.03
  firewall:    0.45   ← high, "firewall" is the subject doing the blocking
  blocked:     0.00
  the (2):     0.02
  malicious:   0.28   ← high, describes the thing being blocked
  connection:  0.15
  from:        0.02
  the (3):     0.01
  suspicious:  0.03
  endpoint:    0.01
```

These are example weights, and they add up to 1.00. A trained model learns which words are relevant to each word's meaning in context.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_attention_arrows.png" alt="A row of five word boxes spelling 'the firewall blocked malicious connection'. The middle word 'blocked' is highlighted in orange. Arrows lead from 'blocked' to the same words in a second row below. The thickest arrow points to 'firewall' (0.45), then 'malicious' (0.28) and 'connection' (0.24). A thin arrow points to 'the' (0.03). Caption above: 'When the model processes blocked, it asks every other word: how much do you matter to me?'">
  <div class="vis-caption">The same idea for the short sentence of the lab. The thicker the arrow, the higher the weight. "firewall" wins (it does the blocking) and "malicious" comes second (it describes what is blocked).</div>
</div>

---

## Concept: Query, key, value

Attention uses three learned matrices to compute weights:

```text
For each position i:
  Q_i = embedding_i × W_Q     "what am I looking for?"
  K_j = embedding_j × W_K     "what do I contain?"
  V_j = embedding_j × W_V     "what will I contribute if selected?"

score(i→j) = softmax over j of ( Q_i · K_j / sqrt(d_k) )
Output_i   = sum over j of score(i→j) × V_j
```

Think of it as a search engine:

- **Query**: the word asking "what context do I need?"
- **Key**: each word advertising "here is what I'm about"
- **Value**: what each word actually contributes to the output

**Query-Key-Value Flow for "blocked":**

| Step | Operation                                    | Result                                 |
|-----:|:---------------------------------------------|:---------------------------------------|
|    1 | "blocked" embedding x W_Q                    | Q: "what am I looking for?"            |
|    2 | Q dot K_firewall, ..., each / sqrt(d_k)      | 2.70 (firewall), 2.23 (malicious), ... |
|    3 | Softmax across all positions                 | 0.45 (firewall), 0.28 (malicious), ... |
|    4 | 0.45 x V_firewall + 0.28 x V_malicious + ... | **Context vector for "blocked"**       |

The five example scores for "the firewall blocked malicious connection" are 0.00, 2.70, -3.00, 2.23 and 2.08. You can check step 3 in Python:

```python
import numpy as np

scores = np.array([0.00, 2.70, -3.00, 2.23, 2.08])
weights = np.exp(scores) / np.exp(scores).sum()
print(np.round(weights, 2))
```

Output:

```text
[0.03 0.45 0.   0.28 0.24]
```

The third weight is really 0.0015 and is only rounded to 0. A softmax weight is always a little above 0.

---

## Concept: The attention matrix

For a sequence of n tokens, the attention matrix has shape (n, n). Entry [i][j] is how much position i attends to position j.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_attention_matrix.png" alt="A 5×5 heatmap titled 'Attention matrix — gold row is blocked'. Rows and columns are labelled the, firewall, blocked, malicious, connection. Cells are coloured on a yellow-to-blue gradient with the numerical attention weight written in each cell. The 'blocked' row (third row) is highlighted with a thick gold border. In that row, the cell for 'firewall' (0.45) is the darkest, followed by 'malicious' (0.28) and 'connection' (0.24); the diagonal cell ('blocked' to itself) is 0.00.">
  <div class="vis-caption">The full 5×5 attention matrix. Each row is one word asking "what should I look at?" — and the row's values sum to 1.0, as they do after a softmax. The gold-highlighted "blocked" row is the same one visualised by the arrow diagram above, but here you can read the exact numerical weights.</div>
</div>

Rows sum to 1.0, as they do after a softmax. The weights are written by hand so that the pattern is easy to read. You use the same matrix in the lab.

Reading the "blocked" row:

> **firewall** (0.45) is the strongest: "who blocked?" **malicious** (0.28) is second: it describes what was blocked.

### What is different in a real model

- **Models that write text cannot look ahead.** In this matrix "blocked" also looks at "malicious" and "connection", which come after it. Encoder models such as [BERT](https://arxiv.org/abs/1810.04805) and `all-MiniLM-L6-v2` work like this. GPT-style models hide every later word: all weights to the right of the diagonal are 0, and the rest of the row still sums to 1.
- **There are many matrices.** `all-MiniLM-L6-v2` computes 72 of them for each text (6 layers with 12 heads each).
- **They are harder to read.** In the six sentences checked for this lesson, more than half of the attention heads gave the largest weight to the special tokens `[CLS]` and `[SEP]`, not to a word of the sentence.

---

## What each task asks you to do

### Task 1: Build a toy attention matrix

Given a 5-word sentence, create a 5×5 attention weight matrix using the values provided. Confirm each row sums to 1.0.

### Task 2: Interpret attention

For each word, print which word it attends to most. This reveals which words the model considers most relevant to each position.

### Task 3: Compute a weighted context vector

For word index 2 ("blocked"), compute its context vector: the weighted sum of value vectors. This is the output of the attention layer for that position.

### Task 4: Visualise as a grid (bonus)

Print the attention matrix as a formatted number grid with word labels on both axes.

---

## Common mistakes

- **Row doesn't sum to 1.0**: Manually verify your values sum to 1.0 per row. If you compute from raw scores, apply `np.exp(row) / np.exp(row).sum()`.
- **Context vector shape wrong**: Value vectors have shape `(embedding_dim,)`. Use `attention[2] @ values` for the weighted sum. This is the cleanest NumPy idiom.
- **Wrong order**: `values @ attention[2]` also runs here, because there are five words and five numbers per word. The result is wrong. The context vector for "blocked" must start with 0.726.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
