# Lab: Document Chunking

You cut one short security text in three ways and count what each way costs. Everything runs with the Python standard library, so there is nothing to install. Create a file called `01_chunking.py` and add the code step by step.

## Step 1: Add the document

The text has 124 words in 7 sentences. It is small on purpose, so that you can see where every chunk begins and ends.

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

## Step 2: Cut after every 60 words

This function counts words and drops a last piece of fewer than 10 words. The labs use 60 words, because their texts are short.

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
print(f"\nFixed-size chunks (size=60): {len(fixed_chunks)} chunks")
for i, chunk in enumerate(fixed_chunks[:2], 1):
    print(f"  Chunk {i} starts: {chunk[:150]}...")
    print(f"  Chunk {i} ends:   ...{chunk[-75:]}")
```

Run the file. The long lines are shortened here with `[...]`:

```text
Fixed-size chunks (size=60): 2 chunks
  Chunk 1 starts: Mimikatz is a credential dumping tool that extracts [...]
  Chunk 1 ends:   ... Detection relies on monitoring LSASS memory access by [...]
  Chunk 2 starts: using Sysmon Event ID 10. Unexpected access to [...]
  Chunk 2 ends:   ...r directory service access, and baseline normal [...]
```

Look at the cut: the detection sentence begins in chunk 1, and its answer, Event ID 10, opens chunk 2. The last four words of the document are gone, because they were too short for a chunk.

## Step 3: Add an overlap of 15 words

The loop now moves on by 45 words instead of 60, so every chunk repeats the last 15 words of the one before.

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

You get 3 chunks. Chunk 2 now starts with "kerberos::golden", 15 words earlier, and holds the whole detection sentence.

> **Warning:** The overlap must be smaller than the chunk size. If both are equal, the step is 0 and `range` stops with an error.

## Step 4: Cut between sentences

The pattern splits after a full stop, a question mark or an exclamation mark. Joining the words first puts the text on one line.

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

You get 4 chunks with 33, 32, 37 and 22 words. No sentence is cut, but the sizes differ. The pattern would also split after an abbreviation such as "e.g.", so check it on your own texts.

## Step 5: Compare the three (bonus)

Which method keeps the most sentences whole, and how many words does it store for that?

```python
strategies = {
    "fixed":    fixed_chunks,
    "overlap":  overlap_chunks,
    "sentence": sentence_chunks,
}

sentences = chunk_sentences(DOCUMENT, sentences_per_chunk=1)
print(f"\n{'Strategy':<8} | Chunks | Words stored | Whole sentences")
for name, chunks in strategies.items():
    stored = sum(len(c.split()) for c in chunks)
    whole = sum(any(s in c for c in chunks) for s in sentences)
    print(f"{name:<8} | {len(chunks):>6} | {stored:>12} | {whole} of {len(sentences)}")
```

```text
Strategy | Chunks | Words stored | Whole sentences
fixed    |      2 |          120 | 5 of 7
overlap  |      3 |          154 | 7 of 7
sentence |      4 |          124 | 7 of 7
```

Now ask a question. This plain search counts how many words of the question appear in each chunk:

```python
query = "how to detect mimikatz LSASS"
query_words = set(query.lower().split())

print(f"\nQuery: '{query}'")
print("Best matching chunk per strategy:")
for name, chunks in strategies.items():
    scored = [(sum(1 for w in query_words if w in c.lower()), c) for c in chunks]
    best_score, best_chunk = max(scored, key=lambda x: x[0])
    print(f"\n  [{name}] score={best_score}, "
          f"all chunks: {[score for score, _ in scored]}")
    print(f"  {best_chunk[:150]}...")
```

All three methods return chunk 1, because it names Mimikatz. The answer, Event ID 10, is in chunk 2 each time. A word count cannot tell an important word from a filler: "to" scores as much as "lsass", and it even matches inside "tool". The next lab replaces the count with vectors.
