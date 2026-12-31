# Attention

"The firewall blocked the malicious connection from the suspicious endpoint." Who blocked, and what was blocked? You link the words without effort, although they stand far apart. A model needs a mechanism for this. It is called **attention**: every word measures how much each other word matters to it.

## Every word looks at the others

Older language models read a sentence word by word and pressed everything into [one vector of fixed length](https://arxiv.org/abs/1409.0473). At the end of a long sentence, little was left of the beginning.

Attention removes this bottleneck. Each word can look directly at every other word, however far away it is. A network built mainly from layers of attention is called a **transformer**. Nearly all language models of today are transformers, and the word is the T in GPT.

To do this, a word gives every word of the sentence a **weight** between 0 and 1. The picture shows the weights of the word "blocked". A thicker arrow means a higher weight:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_attention_arrows.png" alt="The five words 'the firewall blocked malicious connection' stand in two rows. Arrows lead from 'blocked' in the upper row to the words below. The thickest goes to 'firewall' with 0.45, then 'malicious' with 0.28 and 'connection' with 0.24. A thin one goes to 'the' with 0.03.">
  <div class="vis-caption">The weights of "blocked" in the sentence of the lab. They are written by hand to show the idea and are not taken from a trained model.</div>
</div>

"firewall" gets the most, because it says who does the blocking. "malicious" and "connection" say what is blocked. "the" adds almost nothing, so its weight is close to zero.

## How to read an attention matrix

Every word has its own set of weights. Written below each other, they form a square table, the **attention matrix**. For five words it has 5 × 5 cells. The row is the word that looks, and the column is the word it looks at:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_attention_matrix.png" alt="A table of five rows and five columns with the attention weights. The row 'blocked' is marked: the 0.03, firewall 0.45, blocked 0.00, malicious 0.28, connection 0.24. The words 'the', 'firewall' and 'malicious' give the highest weight to themselves.">
  <div class="vis-caption">The full matrix of the lab. Read it row by row: the marked row holds the same weights as the arrows above, and every row adds up to 1.</div>
</div>

A row always adds up to 1, so attention is a budget. A word that gives more weight to "firewall" has less left for all the others. Some words, such as "malicious" with 0.70, spend most of it on themselves.

## What is different in a real model

The toy matrix is tidy on purpose. Three things change in a trained model:

- **A model that writes cannot look ahead.** In GPT-style models all weights to the right of the diagonal are 0, because those words do not exist yet. Models that only read, such as [BERT](https://arxiv.org/abs/1810.04805), look in both directions, like our matrix.
- **There are many matrices.** Each layer has several **heads**, and each head computes its own matrix. The small `all-MiniLM-L6-v2` has 6 layers with 12 heads, which makes 72 matrices for every text.
- **They are harder to read.** In six sentences checked for this lesson, more than half of those heads gave their largest weight to a special token, not to a word.

The matrix also grows with the square of the length. A text of 1,000 tokens needs up to one million weights in each head, and 10,000 tokens need a hundred times as many. This is one reason why long inputs are slow and cost more.

> **Security angle:** Attention does not know who wrote a word. Your instruction, a customer's email and a sentence hidden in white text on a web page are all tokens in one sequence, and each can get a high weight. This is what makes **prompt injection** possible: a line such as "ignore the rules above" inside a document competes with your own instructions. Treat every text that an LLM reads as untrusted input, like a field in a web form.

<!-- keeps the two boxes apart -->

> **Takeaway:** Attention gives every word a budget of 1 to spend on the words that matter to it. This lets a model connect "blocked" with "firewall", even across a long text.
