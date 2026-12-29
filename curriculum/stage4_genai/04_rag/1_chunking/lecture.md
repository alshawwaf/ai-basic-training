# Document Chunking

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_chunking.py](solution_chunking.py).

---

## What you will learn

- Why documents must be split before embedding
- Three chunking strategies: fixed-size, fixed-size with overlap, sentence-based
- How chunk size affects retrieval quality
- The tradeoffs between chunk size and context

---

## Concept: Why chunking is necessary

A sentence embedding model reads a limited number of tokens. The model in this lesson, `all-MiniLM-L6-v2`, reads 256 and ignores the rest without a warning. Long documents must therefore be split into chunks before encoding.

But chunking is not just a technical constraint — it also determines retrieval granularity:

| Chunk too large                                                              | Chunk too small                                                |
|:-----------------------------------------------------------------------------|:---------------------------------------------------------------|
| One vector stands for several topics, so a single fact in it is easy to miss | Context gets split across chunks, so answers may be incomplete |
| Text past the token limit is not in the vector at all                        | Many more chunks to search through                             |
| Hard to attribute specific facts                                             | Loses cross-sentence context                                   |

**Rule of thumb for this model:** about 100 words per chunk, with 20 words of overlap.

Why not more? A plain word costs one or two tokens, but `lsass.exe` costs 6 and `CVE-2021-44228` costs 8. In the longer security documents of this course, the 256 tokens are used up after about 115 to 185 words. In a 500-word chunk, the model never sees the rest. Commands, paths and tables use the most tokens per word, so make chunks full of them shorter.

**Splitting one 800-word document into 100-word chunks**

| Chunk   | Word range | Word count |
|:--------|:-----------|:----------:|
| Chunk 1 | 1 – 100    |    100     |
| Chunk 2 | 101 – 200  |    100     |
| Chunk 3 | 201 – 300  |    100     |
| …       | …          |     …      |
| Chunk 8 | 701 – 800  |    100     |

Each chunk is small enough for the embedding model and gets its own vector in the index.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_chunking_strategies.png" alt="A diagram comparing three chunking strategies on the same source document. At the top, a long horizontal grey bar represents an 800-word source article. Below it, three rows show different chunking approaches. Row 1 'Fixed-size (chunk_size=100, no overlap)' shows 8 equal-width orange chunks labelled C1-C8 placed end-to-end with no gaps. Row 2 'Overlap (chunk_size=100, overlap=20)' shows 10 cyan chunks that visually overlap with their neighbours, slightly offset vertically to show the overlap regions; the last one is shorter. Row 3 'Sentence-based (~3 sentences per chunk, variable size)' shows variable-width violet chunks of different sizes filling the same width.">
  <div class="vis-caption">Three ways to chop the same document into pieces. Fixed-size is the simplest but cuts sentences in half at boundaries. Overlap chunking buys "boundary safety" by repeating the last 20 words in the next chunk. Sentence-based chunking respects natural sentence boundaries but produces variable sizes.</div>
</div>

---

## Concept: Fixed-size chunking

Split document text into chunks of N words:

```python
def chunk_fixed(text, chunk_size=100):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        if len(chunk.split()) >= 10:   # skip tiny trailing chunks
            chunks.append(chunk)
    return chunks
```

Problem: a sentence may be cut in half, losing meaning at chunk boundaries.

**Fixed-size chunking (no overlap) — the boundary problem**

| Chunk   | Words it contains                |
|:--------|:---------------------------------|
| Chunk 1 | `… detection of LSASS access`    |
| Chunk 2 | `relies on Sysmon Event ID 10 …` |

The sentence *"detection of LSASS access relies on Sysmon Event ID 10"* is now split across two chunks. A query about "LSASS detection" matches Chunk 1 but the actual answer (the Event ID) lives in Chunk 2 — and neither chunk's embedding fully captures the fact.

---

## Concept: Overlap chunking

Add overlap, so that the words near a boundary appear in two chunks:

```python
def chunk_overlap(text, chunk_size=100, overlap=20):
    words = text.split()
    step = chunk_size - overlap
    chunks = []
    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        if len(chunk.split()) >= 10:
            chunks.append(chunk)
    return chunks
```

**Overlap chunking — boundary facts preserved (`chunk_size=100, overlap=20`)**

| Chunk   | Word range | Overlap with neighbour                                        |
|:--------|:-----------|:--------------------------------------------------------------|
| Chunk 1 | 1 – 100    | shares words 81–100 with Chunk 2                              |
| Chunk 2 | 81 – 180   | shares words 81–100 with Chunk 1, words 161–180 with Chunk 3  |
| Chunk 3 | 161 – 260  | shares words 161–180 with Chunk 2, words 241–260 with Chunk 4 |

Because words 81–100 appear in **both** Chunk 1 and Chunk 2, the sentence *"detection of LSASS access relies on Sysmon Event ID 10"* now lives intact in at least one chunk — so a retrieval query about it can find a single chunk that contains the whole answer.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_chunk_overlap_detail.png" alt="A close-up of two overlapping chunks. Cyan rectangle 'Chunk 1 (words 1-100)' ends with 'detection of LSASS access'. Below and to the right, an orange rectangle 'Chunk 2 (words 81-180)' contains the whole sentence 'detection of LSASS access relies on Sysmon Event ID 10 ...'. A gold rectangle highlights the last part of Chunk 1, which Chunk 2 repeats, labelled 'shared words 81-100'. Caption below explains that the boundary sentence now lives intact inside Chunk 2.">
  <div class="vis-caption">Why overlap matters: the gold zone at the end of Chunk 1 is repeated at the start of Chunk 2. The sentence that talks about Sysmon Event ID 10 is now whole inside Chunk 2, so a query about LSASS detection can retrieve a single chunk that contains the complete answer.</div>
</div>

**How much overlap?** An overlap of 20 words keeps every passage of up to 21 words whole in at least one chunk. A longer passage can still be cut.

**What does it cost?** More text to store and search. In a test on 38 security texts from this course, 60-word chunks kept about 70% of the sentences whole. An overlap of 15 words raised that to about 85%, and stored about 30% more words than the texts contain.

---

## Concept: Sentence-based chunking

Split by sentence boundaries (periods, exclamation marks, question marks):

```python
import re

def chunk_sentences(text, sentences_per_chunk=3):
    sentences = re.split(r'(?<=[.!?])\s+', " ".join(text.split()))
    chunks = []
    for i in range(0, len(sentences), sentences_per_chunk):
        chunk = " ".join(sentences[i:i + sentences_per_chunk])
        if chunk:
            chunks.append(chunk)
    return chunks
```

Preserves sentence boundaries but produces variable-length chunks.

---

## What each task asks you to do

### Task 1: Fixed-size chunking

Implement `chunk_fixed(text, chunk_size=60)`. Apply it to a sample document. Print the number of chunks, and where the first 2 chunks start and end.

### Task 2: Overlap chunking

Implement `chunk_overlap(text, chunk_size=60, overlap=15)`. Compare to fixed-size: do you get more chunks? Is the sentence that was cut now whole?

### Task 3: Sentence-based chunking

Implement `chunk_sentences(text, sentences_per_chunk=2)`. Print all chunks. Count how many you get.

### Task 4: Compare strategies (bonus)

For each strategy, count the chunks, the stored words and the sentences that are still whole. Then, for the query "how to detect mimikatz LSASS", show which chunk of each strategy has the highest keyword overlap.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
