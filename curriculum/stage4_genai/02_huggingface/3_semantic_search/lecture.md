# Semantic Search over a Security Knowledge Base

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_semantic_search.py](solution_semantic_search.py).

---

## What you will learn

- How to build a minimal semantic search engine from scratch
- How to pre-compute and store embeddings for a document corpus
- How to rank results by cosine similarity
- When to use keyword search instead
- Why this is the retrieval half of a RAG pipeline

---

## Concept: The two-phase architecture

**Phase 1 — Indexing (done once, offline):**

```text
documents → encode → embedding matrix (N × 384)
```

**Phase 2 — Query (done at search time):**

```text
query string → encode → query vector (1 × 384)
             ↓
cosine_similarity(query_vector, embedding_matrix)
             ↓
top-k scores → return ranked documents
```

Phase 2 is fast because document embeddings were computed in Phase 1. Only the query needs encoding at runtime.

**Semantic search — two-phase architecture**

| Phase           | When it runs                    | Input                            | Operation                                                          | Output                                                                 |
|:----------------|:--------------------------------|:---------------------------------|:-------------------------------------------------------------------|:-----------------------------------------------------------------------|
| **1. Indexing** | offline, once per corpus update | `Doc 1 … Doc N`                  | `model.encode(docs)`                                               | Embedding matrix `(N, 384)`, kept in memory in the lab                 |
| **2. Query**    | real-time, every search         | `"how to stop credential theft"` | `model.encode(query)` → `cosine_similarity(q, matrix)` → `argsort` | top-k documents with scores: `mimikatz (0.4074)`, `phishing (0.1931)`  |

Phase 1 is the expensive step (encode every document once). Phase 2 only encodes the *query* and runs a single matrix-vector cosine similarity, so it stays fast even with thousands of documents. In a test, comparing one query with 10,000 vectors took 0.04 to 0.1 seconds on a CPU.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_search_two_phase.png" alt="A two-row pipeline diagram. Top row labelled 'PHASE 1 — Indexing (offline, once per corpus update)' shows three boxes: 'Doc 1 ... Doc N' → 'model.encode(docs)' → 'Embedding matrix (N, 384) on disk'. Bottom row labelled 'PHASE 2 — Query (real-time, every search)' shows four boxes: '&quot;how to stop credential theft&quot;' → 'encode(query) (1, 384)' → 'cosine vs index' → 'top-k results'. Caption at the bottom notes 'phase 1 is the slow step — phase 2 only encodes the query'.">
  <div class="vis-caption">The two phases in one picture. Phase 1 happens once. A real system saves the result on disk, the lab keeps it in memory. Phase 2 runs every time a user searches and is fast, because all document vectors are already there.</div>
</div>

---

## Concept: Semantic search and keyword search

Here is the same query against the six documents of the lab:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_keyword_vs_semantic.png" alt="Two side-by-side panels under the query 'how to stop credential theft'. Left red-bordered panel 'Keyword search': the text must contain 'credential' and 'theft', result 0 of 6 documents, because the Mimikatz text says 'plaintext passwords and NTLM hashes' and never 'theft'. Right green-bordered panel 'Semantic search': 1. Mimikatz Credential Theft 0.4074, 2. Phishing Email Analysis 0.1931, 3. Lateral Movement Detection 0.1570. A note says that places 2 and 3 do not answer the question, and that semantic search always returns something.">
  <div class="vis-caption">Real results for the six documents of the lab. Keyword search finds nothing, because no document text has both words. Semantic search puts the right document first.</div>
</div>

The Mimikatz text talks about "plaintext passwords and NTLM hashes" and never uses the word "theft". Semantic search still puts it first, because it compares meaning. Keyword search compares strings.

Now the other way round. Take 20 lines such as "CVE-2021-44228: remote code execution in Apache Log4j", each about a different vulnerability. The query is only the number, for example "CVE-2021-44228":

| Search   | Right line in first place |
|:---------|:--------------------------|
| Keyword  | 20 of 20                  |
| Semantic | 3 of 20                   |

A number says very little to a model that was trained on the meaning of sentences. Semantic search put the Log4j line in place 11.

**Keyword vs semantic search: which one for what**

|                  | Keyword search                                      | Semantic search                                                              |
|:-----------------|:----------------------------------------------------|:-----------------------------------------------------------------------------|
| **It matches**   | the exact string                                    | the topic of the sentence                                                    |
| **Good for**     | CVE numbers, IP addresses, hashes, host names       | questions in your own words                                                  |
| **Failure mode** | misses text that says the same thing in other words | returns something even when nothing fits; the right document can be far down  |

---

## Concept: Knowledge base structure

```python
KB = [
    {"id": "log4shell", "title": "CVE-2021-44228 Log4Shell", "text": "..."},
    {"id": "mimikatz", "title": "Mimikatz Credential Theft", "text": "..."},
]
```

The `text` field is what gets encoded. `title` and `id` are metadata returned with results but not used for matching.

---

## What each task asks you to do

### Task 1: Index the knowledge base

Encode all 6 document `text` fields. Print confirmation with embedding shape.

### Task 2: Implement the search function

Write `search(query, top_k=3, min_score=0.0)` → list of `(score, doc)` tuples. Sort by score descending.

### Task 3: Run 3 queries

Test with 3 security questions. Print ranked results with scores. Check whether the right document is first, and by how much.

### Task 4: Use threshold filtering (bonus)

Call `search()` with `min_score` set to 0.4 and then to 0.2. See which questions still get an answer, and whether the stricter threshold hides a right one.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
