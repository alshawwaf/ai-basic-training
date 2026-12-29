# Sentence Embeddings

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_sentence_embeddings.py](solution_sentence_embeddings.py).

---

## What you will learn

- How sentence-transformers encode entire sentences as single dense vectors
- Why sentence embeddings differ from word embeddings
- How cosine similarity enables semantic comparison
- What a high score means, and what it does not mean
- The search step of the RAG system you build in Lesson 4.4

---

## Concept: Sentence embeddings vs word embeddings

In Lesson 4.1 you wrote a toy embedding matrix by hand (20 tokens, 4 numbers each) and computed cosine similarity with `np.dot` and `np.linalg.norm`. The calculation in this lesson is the same. Two things change:

- The vectors are real output of a trained model, with **384 numbers** each.
- One vector stands for **a whole sentence**, not for one token.

Word embeddings give one vector per token. There is no vector for the sentence as a whole.

Sentence embeddings encode the **entire sentence** into one vector that captures what it is about:

```text
"The system was compromised via phishing"   → [-0.051,  0.056, -0.008, ...]   (384 dimensions)
"A spear-phishing email led to the breach"  → [-0.079,  0.047,  0.063, ...]
"Pizza delivery takes 30 minutes"           → [ 0.010,  0.040,  0.014, ...]
```

You cannot see from the first few numbers which two sentences belong together. A single number has no meaning of its own. The likeness shows when you compare all 384 numbers at once, which is what cosine similarity does.

**Sentence embedding — one vector for the whole sentence**

| Sentence                                     | 384-dim vector                 | Cosine similarity with row 1 |
|:---------------------------------------------|:-------------------------------|:-----------------------------|
| `"The system was compromised via phishing"`  | `[-0.051, 0.056, -0.008, ...]` | 1.00                         |
| `"A spear-phishing email led to the breach"` | `[-0.079, 0.047, 0.063, ...]`  | 0.66, same topic             |
| `"Pizza delivery takes 30 minutes"`          | `[0.010, 0.040, 0.014, ...]`   | 0.05, unrelated              |

---

## Concept: The SentenceTransformer model

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")  # 91 MB download, runs on a CPU
embeddings = model.encode(["sentence one", "sentence two"])

# shape: (2, 384)
```

`all-MiniLM-L6-v2` was trained on more than 1 billion sentence pairs. Sentences that belong together were pulled together, the others pushed apart (contrastive learning). It is small, so it is a good model to learn with. It reads only the first 256 word pieces of a text and ignores the rest ([model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)).

---

## Concept: Picking an embedding model

`all-MiniLM-L6-v2` is a common first choice, but it is one of many. Models differ in quality, in language, in how much text they read, and in the length of their vectors. Longer vectors need more storage and make the search slower.

| Embedding model                                 | Numbers per vector | Notes                                          |
|:------------------------------------------------|-------------------:|:-----------------------------------------------|
| `all-MiniLM-L6-v2` (free, runs locally)         |                384 | Small and fast, good for learning              |
| Cohere `embed-v5.0-pro`                         |              2,048 | API, shorter vectors (from 256) can be chosen  |
| OpenAI `text-embedding-3-small`                 |              1,536 | API, about 6 times cheaper than the large one  |
| OpenAI `text-embedding-3-large`                 |              3,072 | API, slightly better on the MTEB benchmark     |

Lengths are the defaults given by [OpenAI](https://developers.openai.com/api/docs/guides/embeddings) and [Cohere](https://docs.cohere.com/docs/cohere-embed).

> **Important:** all vectors that you compare must come from the **same model**. A MiniLM vector and an OpenAI vector have nothing to do with each other. Pick one model when you build your index, and use the same model for the queries.

---

## Concept: Cosine similarity

```python
from sklearn.metrics.pairwise import cosine_similarity

# cosine_similarity(A, B) returns values from -1 (opposite direction) to +1 (same direction)
scores = cosine_similarity(embeddings)  # shape: (N, N)
```

**Cosine similarity matrix (N × N)** for the three sentences above, in the same order:

|            | Sent A | Sent B | Sent C |
|:-----------|-------:|-------:|-------:|
| **Sent A** |   1.00 |   0.66 |   0.05 |
| **Sent B** |   0.66 |   1.00 |   0.11 |
| **Sent C** |   0.05 |   0.11 |   1.00 |

The diagonal is always 1.00 (every sentence is identical to itself). Sentences A and B score 0.66: the same event in other words. Sentence C scores 0.05 and 0.11 with them: unrelated.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_sentence_similarity.png" alt="A 6 by 6 heatmap of cosine similarities from all-MiniLM-L6-v2 for six sentences: outbound connection to a suspicious IP after powershell, powershell launched with an encoded command from word.exe, user logged in from a new location, DNS query to a known C2 domain, multiple failed login attempts, and an order shipped via FedEx. The diagonal is 1.00. The highest other scores are 0.31 for the two PowerShell sentences and 0.22 for the two login sentences. All other pairs lie between -0.09 and 0.18.">
  <div class="vis-caption">Six other sentences, every pair compared with the same model. Only two pairs share a topic: the two PowerShell sentences (0.31) and the two login sentences (0.22). The other security sentences score hardly higher with each other than with the FedEx sentence in the last row.</div>
</div>

---

## Concept: What the score does not tell you

A high score means that two sentences are about the same thing. It does not mean that they say the same thing, and it does not tell good from bad. These are real scores from `all-MiniLM-L6-v2`:

| Kind of pair                        | Example                                                                                                | Score | Range in a small test  |
|:------------------------------------|:-------------------------------------------------------------------------------------------------------|------:|:-----------------------|
| Unrelated                           | "The system was compromised via phishing" and "Pizza delivery takes 30 minutes"                        |  0.05 | -0.01 to 0.05, 6 pairs |
| Same meaning, other words           | "The server is not responding" and "The host is down"                                                  |  0.44 | 0.44 to 0.73, 7 pairs  |
| Same action, one normal, one attack | "Administrator created a new user account on DC-01" and "Attacker created a new user account on DC-01" |  0.79 | 0.44 to 0.86, 6 pairs  |
| Opposite meaning                    | "The host is infected" and "The host is not infected"                                                  |  0.95 | 0.87 to 0.96, 6 pairs  |

The pairs with the opposite meaning score highest. The two sentences differ by only one word, and one word changes little for this model. So do not use one fixed number as "same" or "different", and do not use similarity to decide whether an event is an attack. Use it to find text about a topic.

---

## What each task asks you to do

### Task 1: Load model and encode sentences

Load `all-MiniLM-L6-v2`. Encode 6 security sentences. Print the shape of the result.

### Task 2: Similarity matrix

Compute a 6×6 cosine similarity matrix. Print it rounded to 2 decimal places. Check whether the attacks form a group.

### Task 3: Semantic search

For a query sentence, find and print the most similar entry in the set.

### Task 4: Batch timing benchmark (bonus)

Compare `model.encode(texts)` vs `model.encode(texts, batch_size=1)` on 100 sentences. Batch encoding should be faster. By how much depends on your computer.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
