# Lab — Exercise 1: Document Chunking

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_chunking.py` in this folder.

> No API key or external libraries required — this exercise uses only the Python standard library.

---

## Step 2: Add the imports and document

`re` is needed for sentence-boundary splitting in Step 5. The sample document is a short security article about Mimikatz: 124 words in 7 sentences. It is small on purpose, so you can see where every chunk begins and ends.

```python
import re

DOCUMENT = """
Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes
from Windows LSASS memory. It was created by Benjamin Delpy and is used by both red teams
and threat actors. Common techniques include sekurlsa::logonpasswords for plaintext creds,
lsadump::dcsync for domain replication, and kerberos::golden for Golden Ticket attacks.

Detection relies on monitoring LSASS memory access by non-system processes using Sysmon
Event ID 10. Unexpected access to lsass.exe from tools like procdump, taskmgr, or
unsigned binaries should trigger high-severity alerts.

Mitigations include enabling Windows Credential Guard, disabling WDigest authentication,
placing high-value accounts in the Protected Users group, and enabling LSA Protection.
For Active Directory environments, enable audit policies for directory service access,
and baseline normal replication (Event ID 4662) to detect unauthorized dcsync.
""".strip()
```

---

## Step 3: Fixed-size chunking

Fixed-size chunking splits the text into equal slices of N words. The minimum length check (10 words) drops any tiny fragment at the end. The size here is 60 words, the same as in exercises 2 and 3.

Add this to your file:

```python
def chunk_fixed(text, chunk_size=60):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        if len(chunk.split()) >= 10:
            chunks.append(chunk)
    return chunks

fixed_chunks = chunk_fixed(DOCUMENT, chunk_size=60)
print(f"Fixed-size chunks (size=60): {len(fixed_chunks)} chunks")
for i, chunk in enumerate(fixed_chunks[:2], 1):
    print(f"  Chunk {i} starts: {chunk[:150]}...")
    print(f"  Chunk {i} ends:   ...{chunk[-75:]}")
```

Run your file. You should see:

```text
Fixed-size chunks (size=60): 2 chunks
  Chunk 1 starts: Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes from Windows LSASS memory. It was created by Benjamin Delpy an...
  Chunk 1 ends:   ... Detection relies on monitoring LSASS memory access by non-system processes
  Chunk 2 starts: using Sysmon Event ID 10. Unexpected access to lsass.exe from tools like procdump, taskmgr, or unsigned binaries should trigger high-severity alerts. ...
  Chunk 2 ends:   ...r directory service access, and baseline normal replication (Event ID 4662)
```

Look at the cut. Chunk 1 ends in the middle of the detection sentence, and `Sysmon Event ID 10` opens chunk 2. No chunk holds the whole fact.

The end of the document is missing too. Its last 4 words would be a third chunk, but that is shorter than 10 words, so the length check dropped it.

---

## Step 4: Overlap chunking

Overlap chunking uses a step smaller than the chunk size, so the words near a boundary appear in two consecutive chunks. With `chunk_size=60` and `overlap=15`, the step is 45.

```python
def chunk_overlap(text, chunk_size=60, overlap=15):
    words = text.split()
    step = chunk_size - overlap
    chunks = []
    for i in range(0, len(words), step):
        chunk = " ".join(words[i:i + chunk_size])
        if len(chunk.split()) >= 10:
            chunks.append(chunk)
    return chunks

overlap_chunks = chunk_overlap(DOCUMENT, chunk_size=60, overlap=15)
print(f"\nOverlap chunks (size=60, overlap=15): {len(overlap_chunks)} chunks")
for i, chunk in enumerate(overlap_chunks[:2], 1):
    print(f"  Chunk {i} starts: {chunk[:150]}...")
    print(f"  Chunk {i} ends:   ...{chunk[-75:]}")
```

Run your file. You should see more chunks than fixed-size because the step is smaller:

```text
Overlap chunks (size=60, overlap=15): 3 chunks
  Chunk 1 starts: Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes from Windows LSASS memory. It was created by Benjamin Delpy an...
  Chunk 1 ends:   ... Detection relies on monitoring LSASS memory access by non-system processes
  Chunk 2 starts: kerberos::golden for Golden Ticket attacks. Detection relies on monitoring LSASS memory access by non-system processes using Sysmon Event ID 10. Unexp...
  Chunk 2 ends:   ...he Protected Users group, and enabling LSA Protection. For Active Directory
```

Chunk 1 still ends at the same word. Chunk 2 now starts 15 words earlier, so the whole detection sentence is inside it.

An overlap of 15 words guarantees this only for a passage of up to 16 words. A longer sentence can still be cut, so make the overlap about as long as your sentences.

---

## Step 5: Sentence-based chunking

Sentence-based chunking splits on sentence boundaries (period/exclamation/question mark) so complete sentences always stay together. The chunks are variable-length but semantically cleaner.

```python
def chunk_sentences(text, sentences_per_chunk=2):
    sentences = re.split(r'(?<=[.!?])\s+', " ".join(text.split()))
    chunks = []
    for i in range(0, len(sentences), sentences_per_chunk):
        chunk = " ".join(sentences[i:i + sentences_per_chunk])
        if chunk:
            chunks.append(chunk)
    return chunks

sentence_chunks = chunk_sentences(DOCUMENT, sentences_per_chunk=2)
print(f"\nSentence chunks (2 per chunk): {len(sentence_chunks)} chunks")
for i, chunk in enumerate(sentence_chunks, 1):
    print(f"  Chunk {i} ({len(chunk.split())} words): {chunk}")
```

Run your file. You should see:

```text
Sentence chunks (2 per chunk): 4 chunks
  Chunk 1 (33 words): Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes from Windows LSASS memory. It was created by Benjamin Delpy and is used by both red teams and threat actors.
  Chunk 2 (32 words): Common techniques include sekurlsa::logonpasswords for plaintext creds, lsadump::dcsync for domain replication, and kerberos::golden for Golden Ticket attacks. Detection relies on monitoring LSASS memory access by non-system processes using Sysmon Event ID 10.
  Chunk 3 (37 words): Unexpected access to lsass.exe from tools like procdump, taskmgr, or unsigned binaries should trigger high-severity alerts. Mitigations include enabling Windows Credential Guard, disabling WDigest authentication, placing high-value accounts in the Protected Users group, and enabling LSA Protection.
  Chunk 4 (22 words): For Active Directory environments, enable audit policies for directory service access, and baseline normal replication (Event ID 4662) to detect unauthorized dcsync.
```

No sentence is cut. Each chunk holds 2 complete sentences, except the last: 7 sentences leave one over. The price is uneven size, here 22 to 37 words.

---

## Step 6: Compare strategies for a query (bonus)

First compare the strategies with numbers. `Words stored` is the cost: every stored word is encoded and searched. `Whole sentences` is the benefit: how many of the 7 sentences you can still find in one piece.

Then try a query. Simple keyword overlap counts how many query words appear in each chunk. It is a rough proxy for relevance.

```python
strategies = {
    "fixed":    fixed_chunks,
    "overlap":  overlap_chunks,
    "sentence": sentence_chunks,
}

# How many sentences survive whole, and how many words you store for that
sentences = chunk_sentences(DOCUMENT, sentences_per_chunk=1)
print(f"\n{'Strategy':<8} | Chunks | Words stored | Whole sentences")
for name, chunks in strategies.items():
    stored = sum(len(c.split()) for c in chunks)
    whole = sum(any(s in c for c in chunks) for s in sentences)
    print(f"{name:<8} | {len(chunks):>6} | {stored:>12} | {whole} of {len(sentences)}")

query = "how to detect mimikatz LSASS"
query_words = set(query.lower().split())
print(f"\nQuery: '{query}'")
print("Best matching chunk per strategy:")
for name, chunks in strategies.items():
    scored = [(sum(1 for w in query_words if w in c.lower()), c) for c in chunks]
    best_score, best_chunk = max(scored, key=lambda x: x[0])
    print(f"\n  [{name}] score={best_score}, all chunks: {[score for score, _ in scored]}")
    print(f"  {best_chunk[:150]}...")

print("\n--- Exercise 1 complete. Move to 02_retrieval.py ---")
```

Run your file. You should see:

```text
Strategy | Chunks | Words stored | Whole sentences
fixed    |      2 |          120 | 5 of 7
overlap  |      3 |          154 | 7 of 7
sentence |      4 |          124 | 7 of 7

Query: 'how to detect mimikatz LSASS'
Best matching chunk per strategy:

  [fixed] score=4, all chunks: [4, 2]
  Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes from Windows LSASS memory. It was created by Benjamin Delpy an...

  [overlap] score=4, all chunks: [4, 3, 2]
  Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes from Windows LSASS memory. It was created by Benjamin Delpy an...

  [sentence] score=3, all chunks: [3, 3, 2, 2]
  Mimikatz is a credential dumping tool that extracts plaintext passwords and NTLM hashes from Windows LSASS memory. It was created by Benjamin Delpy an...
```

**The table.** Fixed-size chunks break 2 of the 7 sentences. Overlap keeps all 7 whole, but stores 154 words for a document of 124. Sentence chunks keep all 7 and store nothing twice.

**The query.** All three strategies return chunk 1, the only chunk that names Mimikatz. (With sentence chunks it is a tie, and `max` takes the first.) The answer, Sysmon Event ID 10, is in chunk 2 each time. A keyword count cannot tell an important word from a filler: `to` scores as much as `lsass`, and it even matches inside `tool` and `monitoring`.

Exercise 2 replaces the count with vectors, which compare meaning. In a test with 18 everyday questions about the documents of exercise 2, vectors put the right document first 16 times and a keyword count 11 times. Vectors are not perfect either. For the query above, the embedding model also ranks chunk 1 first and the chunk with the answer second. That is why a RAG pipeline sends the top 3 chunks to the LLM, not only the best one.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_chunking.py](solution_chunking.py).

**Next step**

- [Exercise 2: Retrieval: Finding Relevant Chunks](../2_retrieval/lecture.md)
- Back to the [lesson index](../README.md)
