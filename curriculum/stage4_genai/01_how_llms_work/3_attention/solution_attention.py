# Exercise 3 — Attention: Which Words Matter to Which
#
# Demonstrates the attention mechanism — the core innovation that makes
# transformers powerful. We use a toy 5-word sentence to show how each
# word "attends to" the others. The weights here are written by hand. A real
# model computes them from its learned query and key matrices.
#
# pip install numpy

import numpy as np

# ============================================================
#   TASK 1: Build a toy attention matrix
# ============================================================
print("=" * 60)
print("  TASK 1: Build a Toy Attention Matrix")
print("=" * 60)

# Our 5-word sentence
sentence = ["the", "firewall", "blocked", "malicious", "connection"]

# Attention weight matrix (5x5)
# Entry [i][j] = how much word i attends to word j.
# Each row sums to 1.0, as it does after a softmax.
# These values are hand-crafted to illustrate the idea. They are not taken
# from a real model:
#   - "blocked" attends strongly to "firewall" (the subject doing the blocking)
#     and "malicious" (the modifier of what was blocked)
#   - "connection" attends to "blocked", to itself and to "malicious"
attention = np.array([
    [0.80, 0.10, 0.05, 0.03, 0.02],   # "the" — mostly self-attends (function word)
    [0.15, 0.65, 0.10, 0.05, 0.05],   # "firewall" — mostly self-attends
    [0.03, 0.45, 0.00, 0.28, 0.24],   # "blocked" — attends to firewall + malicious
    [0.02, 0.08, 0.12, 0.70, 0.08],   # "malicious" — mostly self-attends
    [0.04, 0.12, 0.30, 0.25, 0.29],   # "connection": blocked, itself and malicious
])

# Verify each row sums to 1.0 (softmax constraint)
print("\nAttention matrix shape:", attention.shape)
print("Row sums:", attention.sum(axis=1))


# ============================================================
#   TASK 2: Interpret attention — what does each word attend to?
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: Interpret Attention Weights")
print("=" * 60)

print("\nWhat each word attends to most:")
for i, word in enumerate(sentence):
    # Find the index of the highest attention weight in this row
    max_j = int(np.argmax(attention[i]))
    max_weight = attention[i][max_j]
    target = sentence[max_j]
    print(f'  "{word:<10}" -> attends most to: "{target:<10}" ({max_weight:.2f})')


# ============================================================
#   TASK 3: Compute a weighted context vector
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Weighted Context Vector")
print("=" * 60)

# Value vectors for each word (5 words x 5 dims)
# In a real transformer, these are computed as V = embedding @ W_V.
# Here we define them manually.
values = np.array([
    [ 0.10, -0.20,  0.05,  0.10,  0.05],   # "the"
    [ 0.70,  0.60, -0.30,  0.20,  0.10],   # "firewall"
    [ 0.50,  0.40, -0.10,  0.30,  0.20],   # "blocked"
    [ 0.90,  0.75, -0.50,  0.80,  0.40],   # "malicious"
    [ 0.65,  0.55, -0.25,  0.60,  0.30],   # "connection"
])

# Context vector for "blocked" (index 2):
# weighted sum of all value vectors, using attention[2] as weights.
# This is the core attention computation: output = attention_weights @ values
context_blocked = attention[2] @ values

print(f'\nContext vector for "blocked": {np.round(context_blocked, 3)}')

# Show the two words that contributed most
top2_indices = np.argsort(attention[2])[::-1][:2]
contributors = ", ".join(f"{sentence[j]} ({attention[2][j]:.2f})" for j in top2_indices)
print(f"Top contributors: {contributors}")

# To get the context vectors of all words at once: attention @ values


# ============================================================
#   TASK 4 (Bonus): Visualise as a grid
# ============================================================
print("\n" + "=" * 60)
print("  TASK 4 (Bonus): Attention Grid Visualisation")
print("=" * 60)

# Print the attention matrix as a formatted grid with word labels
labels = ["the", "firwl", "blckd", "malcs", "cnnct"]
print("\n" + " " * 9 + "  ".join(f"{l:<5}" for l in labels))
for i, lbl in enumerate(labels):
    row_str = "   ".join(f"{v:.2f}" for v in attention[i])
    print(f"{lbl:<6} [ {row_str} ]")

# Key takeaway: the attention mechanism lets each word dynamically decide
# which other words are relevant to its meaning in context. "blocked" attends
# to "firewall" (subject) and "malicious" (modifier) rather than treating all
# words equally.

print("\n--- Exercise 3 complete. Next: Lesson 4.2, HuggingFace ---")
