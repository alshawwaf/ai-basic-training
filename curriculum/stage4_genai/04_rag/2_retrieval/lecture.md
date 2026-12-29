# Retrieval: Finding Relevant Chunks

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_retrieval.py](solution_retrieval.py).

---

## What you will learn

- How to encode a corpus of chunks into a vector index
- How to retrieve the top-k most relevant chunks for any query
- How retrieval quality depends on chunk quality
- How to evaluate retrieval: does the right chunk come back?

---

## Concept: From whole-document search to chunk-aware retrieval

In [Lesson 4.2, exercise 3](../../02_huggingface/3_semantic_search/lecture.md) you already built a two-phase semantic search engine: indexing once, then querying. This exercise is the same machine, with one change — instead of encoding *whole documents*, you encode the **chunks** you produced in 4.4.1.

| | 4.2.3 Semantic Search | 4.4.2 Retrieval for RAG |
|:--|:--|:--|
| Unit of indexing | Whole documents | Chunks (from 4.4.1) |
| Index shape | `(num_docs, 384)` | `(num_chunks, 384)` — usually much larger |
| What a "hit" returns | A document to read | A passage the LLM can inline into its prompt |
| Tracked alongside each vector | `doc_id` | `(doc_id, chunk_text)` — you need the text itself, not just a label |

That last row is the only real code change. When you built the index in 4.2.3 you stored `(doc_id, vector)` pairs, because the aim was to point the user at a document. Here you store `(doc_id, chunk_text, vector)` triples, because in the next exercise the *chunk text itself* will be pasted into the LLM's system prompt.

Everything else — `model.encode()`, cosine similarity, `argsort`, top-k — is identical to 4.2.3. If that lesson felt shaky, skim it once before continuing; this exercise will assume you remember it.

---

## Concept: The vector index

After chunking, you encode each chunk into a vector using a sentence embedding model. All chunk vectors together form a **vector index** (an embedding matrix):

```text
Corpus: N chunks
Encode: model.encode(chunks) → shape: (N, 384)

Query: "how to detect LSASS dumping"
Encode: model.encode([query]) → shape: (1, 384)

Retrieve: cosine_similarity(query_vector, index) → scores (N,)
          top_k = argsort(scores)[::-1][:k]
          return [chunks[i] for i in top_k]
```

This is **Phase 1 + Phase 2** of the RAG pipeline — everything except the final LLM generation step.

**Vector retrieval — query embedding vs chunk embeddings**

> Query: `"how to detect LSASS dumping"` → `model.encode()` → `[-0.036, -0.054, -0.027, ...]` (1 × 384)

| Chunk                               | Embedding (first 3 of 384 numbers) | Cosine score |             |
|:------------------------------------|:-----------------------------------|:------------:|:------------|
| **Chunk 1** (`mimikatz`)            | `[-0.038, 0.057, -0.122, ...]`     |   **0.51**   | ← top match |
| Chunk 2 (`mimikatz`)                | `[-0.098, -0.000, -0.104, ...]`    |     0.27     |             |
| …                                   | …                                  |      …       |             |
| Chunk 7 (`lateral_movement`)        | `[0.008, -0.021, -0.034, ...]`     |     0.28     |             |
| …                                   | …                                  |      …       |             |
| Chunk 12 (`network_segmentation`)   | `[0.070, 0.062, 0.063, ...]`       |     0.03     |             |

These are the real values for the 12 chunks of the lab. You cannot see the match in the first three numbers. The score uses all 384.

The retriever computes cosine similarity between the query vector and every chunk vector in one matrix-vector operation, runs `argsort`, and returns the top-k chunks (here chunks 1, 7 and 2). The chunk *text* is then handed to the LLM in the next stage.

---

## Concept: Top-k vs threshold retrieval

**Top-k**: always return the k most similar chunks, regardless of their actual similarity score.

- Reliable — always returns k results
- May include irrelevant chunks if no good match exists

**Threshold**: return all chunks above a minimum similarity score.

- More precise, if the minimum fits your model and your documents
- May return 0 results if the query is outside the knowledge base scope

For RAG, start with top-k = 3. Add a threshold when you have measured one.

**Top-k vs threshold retrieval — same scores, two policies**

> The best scores for the query above: `[0.51, 0.28, 0.27, 0.21, 0.21, 0.19, ...]`

| Policy                   | Returned chunks                                | Note                                                                               |
|:-------------------------|:-----------------------------------------------|:-----------------------------------------------------------------------------------|
| **Top-k (k=3)**          | Chunk 1 (0.51), Chunk 7 (0.28), Chunk 2 (0.27) | always returns exactly 3. Chunk 7 is about lateral movement, not about LSASS       |
| **Threshold (min=0.30)** | Chunk 1 (0.51)                                 | only the strong match. May return 0, also when the answer is in the knowledge base |
| **Top-k + threshold**    | up to k chunks above the threshold             | an upper bound on size *and* a quality floor                                       |

**How high should the threshold be?** No number fits every system. Two questions from lab 3 show why:

| Question                                                     | Answer in the knowledge base? | Best score |
|:-------------------------------------------------------------|:-----------------------------:|:----------:|
| How can I prevent lateral movement between network segments? |              yes              |    0.28    |
| What is the best antivirus software to buy?                  |              no               |    0.26    |

A minimum of 0.60 sounds reasonable, but it would refuse two of the three questions in lab 3, although the knowledge base holds the answers. A lower minimum has little room: the third question reaches 0.28, and an off-topic question in lab 3 still reaches 0.26. So a threshold can drop the clear misses, but it cannot decide alone. The instruction in the prompt has to do the rest, as you will see in exercise 3.

---

## Concept: Retrieval evaluation

For each query where you know the correct answer, check if the answer appears in the top-k retrieved chunks:

```text
Query: "What event ID to look for with Mimikatz?"
Expected in: chunk containing "Sysmon Event ID 10"

Retrieved from the lab's 12 chunks:
  Rank 1 (0.25): mimikatz          "... LSASS memory access ... using Sysmon Event ID 10 ..." ✓
  Rank 2 (0.15): phishing          "... using OSINT from LinkedIn and social media ..."
  Rank 3 (0.13): lateral_movement  "... Event ID 4624 type 3 ..."
```

The expected chunk is at rank 1, so retrieval works for this question. Its score is only 0.25: the rank counts, not a high number. One question proves little, so test with many.

---

## What each task asks you to do

### Task 1: Build the vector index

Chunk the knowledge base using overlap chunking. Encode all chunks. Print the index shape.

### Task 2: Implement retrieve(query, top_k=3)

Encode query, compute cosine similarities, return top_k (score, doc_id, chunk_text) tuples.

### Task 3: Run 3 queries and evaluate

Run 3 security queries. For each, print the top 3 results. Check manually: does the relevant chunk appear at rank 1?

### Task 4: Reciprocal Rank metric (bonus)

For each query, compute the reciprocal rank (1/rank) of the first relevant result. Average across queries = Mean Reciprocal Rank (MRR). Target: at least 0.80.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
