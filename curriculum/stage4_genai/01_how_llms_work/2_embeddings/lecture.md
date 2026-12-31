# Embeddings

In the toy vocabulary "suspicious" has ID 5, "malicious" has ID 6 and "benign" has ID 7. The numbers suggest that "malicious" lies exactly between the other two, which is nonsense. An **embedding** repairs this: it replaces the ID with a list of numbers that places words with related meanings close together.

## Every token has its own row of numbers

The first layer of an LLM is a large table with one row for each token in the vocabulary. The model takes the ID, goes to that row and reads the numbers. This list of numbers is the embedding of the token. A list like this is also called a **vector**.

The table in the lab has 20 rows with 4 numbers each. These are four of the rows:

| ID | Word | Threat | Network | Action | Detection |
|--:|:--|--:|--:|--:|--:|
| 2 | network | 0.20 | 0.90 | 0.10 | 0.30 |
| 5 | suspicious | 0.85 | 0.30 | -0.40 | 0.70 |
| 6 | malicious | 0.90 | 0.25 | -0.50 | 0.65 |
| 7 | benign | -0.70 | 0.10 | 0.60 | -0.30 |

"suspicious" and "malicious" have almost the same row. "network" is high in another column, and "benign" has the opposite signs. In code the lookup is one line, because it only fetches a row:

```python
vector = embeddings[vocab["malicious"]]   # row 6 of the table
```

## Where the numbers come from

The toy values are written by hand, so that each column has a name. A real model starts with random numbers and adjusts them during training, together with all its other weights. No column gets a name, and a single number has no clear meaning. Only the whole row counts.

Why do related words end up close together? Because they appear in similar sentences. "The malware was blocked" and "the ransomware was blocked" are both common. A model that treats the two words alike predicts better, so training pushes their rows towards each other.

Real rows are also much longer. `all-MiniLM-L6-v2`, a small model from the next lesson, uses 384 numbers. Llama 3 with 8 billion parameters uses 4,096 numbers for each of its 128,256 tokens. Its table alone holds about 525 million numbers.

## What a real model has learned

Nobody can look at 384 dimensions. But they can be flattened to two, like a globe on a map. The picture shows eighteen words from `all-MiniLM-L6-v2`. Look for the groups: nobody told the model that they exist.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_embedding_space.png" alt="Eighteen words as points on a flat map, in four groups. Threat words such as malicious, breach and exploit lie together. Network words such as firewall, router and port lie together. Function words such as the and of form a third group, and food words such as pizza and bread a fourth.">
  <div class="vis-caption">Real embeddings, flattened with PCA. The flat map keeps only 25% of the variance in the 384 numbers, so trust the groups more than the exact distances.</div>
</div>

## One vector for a token, or for a whole text

Two kinds of embedding share the name. Inside an LLM there is one vector for each token, and this lesson follows those. An **embedding model** such as `all-MiniLM-L6-v2` goes one step further and returns a single vector for a word, a sentence or a paragraph.

The second kind is the base for search by meaning: a sentence about stolen passwords and a sentence about credential theft get similar vectors. You will use it in the lesson HuggingFace Pre-trained Models.

> **Security angle:** A vector looks like harmless numbers, but it is not anonymous. Researchers trained a model that turns embeddings back into text and recovered [92% of the short texts word for word](https://arxiv.org/abs/2310.06816), including names from clinical notes. If a customer stores embeddings of tickets or contracts, that store needs the same access rules, encryption and location as the original documents.

<!-- keeps the two boxes apart -->

> **Takeaway:** An embedding is a row of numbers learned from context. Words that appear in similar sentences get similar rows, and this is how a model can treat "malware" and "ransomware" as related.
