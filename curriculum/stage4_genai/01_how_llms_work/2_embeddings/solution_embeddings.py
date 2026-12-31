# Embeddings and Comparing Embeddings
#
# Shows how token IDs are converted to dense vectors (embeddings) and
# how cosine similarity measures how similar two words are.
#
# pip install numpy

import numpy as np

# ============================================================
#   TASK 1: Build a toy embedding matrix
# ============================================================
print("=" * 60)
print("  TASK 1: Build a Toy Embedding Matrix")
print("=" * 60)

# Same 20-token vocabulary as in the lab Tokenisation
words = [
    "<UNK>", "the", "network", "connection", "is", "suspicious",
    "malicious", "benign", "port", "scan", "firewall",
    "blocked", "allowed", "traffic", "alert", "endpoint",
    "detected", "attack", "normal", "<EOS>",
]

# Word-to-ID mapping
vocab = {w: i for i, w in enumerate(words)}

# Embedding matrix: 20 tokens x 4 dimensions
# Each row is a hand-crafted vector. The columns stand roughly for:
#   dim 0 ~ threat level       (high = dangerous)
#   dim 1 ~ network-related    (high = involves networking)
#   dim 2 ~ allowed or blocked (positive = allowed, negative = blocked or harmful)
#   dim 3 ~ detection-related  (high = involves monitoring/alerting)
# In a real model a single number has no such clear meaning.
embedding_matrix = np.array([
    [ 0.00,  0.00,  0.00,  0.00],   #  0: <UNK>
    [-0.06, -0.01, -0.01,  0.07],   #  1: the        (function word: short vector, own direction)
    [ 0.20,  0.90,  0.10,  0.30],   #  2: network
    [ 0.15,  0.85,  0.20,  0.20],   #  3: connection
    [-0.05, -0.01, -0.01,  0.06],   #  4: is         (function word)
    [ 0.85,  0.30, -0.40,  0.70],   #  5: suspicious
    [ 0.90,  0.25, -0.50,  0.65],   #  6: malicious  (close to suspicious)
    [-0.70,  0.10,  0.60, -0.30],   #  7: benign     (opposite of malicious)
    [ 0.10,  0.80,  0.30,  0.20],   #  8: port
    [ 0.40,  0.70,  0.50,  0.60],   #  9: scan
    [ 0.05,  0.85, -0.20,  0.40],   # 10: firewall
    [ 0.10,  0.50, -0.60,  0.30],   # 11: blocked
    [-0.10,  0.50,  0.60, -0.10],   # 12: allowed
    [ 0.15,  0.80,  0.10,  0.25],   # 13: traffic
    [ 0.60,  0.40,  0.20,  0.85],   # 14: alert
    [ 0.30,  0.50,  0.10,  0.50],   # 15: endpoint
    [ 0.50,  0.30,  0.40,  0.80],   # 16: detected
    [ 0.95,  0.40, -0.30,  0.50],   # 17: attack
    [-0.50,  0.20,  0.50, -0.20],   # 18: normal
    [ 0.00,  0.00,  0.00,  0.00],   # 19: <EOS>
])

# 20 tokens, each represented as a 4-dimensional vector
print(f"\nEmbedding matrix shape: {embedding_matrix.shape}")


# ============================================================
#   TASK 2: Look up embeddings by word
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: Look Up Embeddings")
print("=" * 60)


def get_embedding(word):
    """Return the embedding vector for a word.

    Looks up the word's ID in the vocabulary, then returns the
    corresponding row from the embedding matrix.
    Falls back to <UNK> (row 0) for unknown words.
    """
    token_id = vocab.get(word, 0)
    return embedding_matrix[token_id]


# Two threat words and one harmless word
print("\nWord embeddings:")
for word in ["malicious", "benign", "attack"]:
    vec = get_embedding(word)
    print(f"  {word:<10}: {vec}")


# ============================================================
#   TASK 3: Compute cosine similarity
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Cosine Similarity")
print("=" * 60)


def cosine_sim(a, b):
    """Cosine similarity: 1.0 = identical direction, 0.0 = orthogonal, -1.0 = opposite."""
    dot = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    # Small epsilon to avoid division by zero (<UNK> is all zeros)
    return dot / (norm_a * norm_b + 1e-8)


# Compare four pairs that should show different similarity levels
pairs = [
    ("malicious", "suspicious"),   # both are threat-related: high
    ("malicious", "benign"),       # opposites in this toy matrix: negative
    ("firewall", "traffic"),       # both network-related: high
    ("the", "attack"),             # unrelated: close to 0
]

print("\nCosine similarities:")
for w1, w2 in pairs:
    score = cosine_sim(get_embedding(w1), get_embedding(w2))
    print(f"  {w1:<10} vs {w2:<10} : {score:.4f}")


# ============================================================
#   TASK 4 (Bonus): Find the most similar words
# ============================================================
print("\n" + "=" * 60)
print("  TASK 4 (Bonus): Most Similar Words")
print("=" * 60)


def most_similar(query_word, top_n=5):
    """Find the top-n most similar words to the query word by cosine similarity."""
    query_vec = get_embedding(query_word)
    similarities = []
    for word, idx in vocab.items():
        # Skip the query word itself and special tokens with zero vectors
        if word in (query_word, "<UNK>", "<EOS>"):
            continue
        sim = cosine_sim(query_vec, embedding_matrix[idx])
        similarities.append((word, sim))
    # Sort by similarity descending
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_n]


# One query from the threat cluster, one from the network cluster
for query in ["attack", "network"]:
    print(f"\nTop 5 words most similar to '{query}':")
    for rank, (word, score) in enumerate(most_similar(query), 1):
        print(f"  {rank}. {word:<12} {score:.4f}")

print("\nDone: you looked up word vectors and compared them with cosine similarity.")
