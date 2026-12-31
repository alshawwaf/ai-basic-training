# Document Chunking

A 20-page runbook holds the answer to an analyst's question in one sentence. If the whole runbook becomes a single vector, that sentence disappears in the mix. So you cut documents into pieces, called **chunks**, and give each piece its own vector. How you cut decides what the search can find later.

## The model stops reading after 256 tokens

An embedding model has a maximum input length. `all-MiniLM-L6-v2` reads 256 tokens and ignores the rest without a warning. Technical text uses them up quickly: a plain word costs one or two tokens, `lsass.exe` costs 6 and `CVE-2021-44228` costs 8. In the longer security documents of this course, the limit is reached after about 115 to 185 words.

The limit is only the first reason. Size also decides how sharp a search can be:

| | Chunk too large | Chunk too small |
|:--|:--|:--|
| The vector | One vector stands for several topics | The vector is sharp, but the context is gone |
| The search | A single fact is easy to miss | The answer is spread over several hits |
| The source | Hard to say which sentence was meant | Exact, but there are many more chunks to search |

A good start for this model is about 100 words per chunk, with an overlap of 20 words. Make chunks shorter if they are full of commands, paths or tables. Then measure, which is the subject of the step Retrieval.

## A fixed size cuts sentences in half

The simplest method counts words and cuts after every N. It does not look at the text, so a cut can land anywhere. This happens in the lab with chunks of 60 words:

| Chunk | What it says about detection |
|:--|:--|
| 1 | "... Detection relies on monitoring LSASS memory access by non-system processes" |
| 2 | "using Sysmon Event ID 10. Unexpected access to lsass.exe ..." |

Chunk 1 says what to watch, and chunk 2 says which event shows it. Whichever of the two the search returns, half of the fact is missing.

## Overlap repeats the words at the border

With overlap, each chunk begins with the last words of the chunk before it. The loop is almost the same; it only takes smaller steps:

```python
step = chunk_size - overlap                  # 100 - 20 = 80
for i in range(0, len(words), step):
    chunk = " ".join(words[i:i + chunk_size])
```

In the picture, the words in the gold box are stored twice. The sentence that was cut in chunk 1 is whole in chunk 2:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_chunk_overlap_detail.png" alt="Two overlapping chunks. Chunk 1 holds words 1 to 100 and ends with 'detection of LSASS access'. Chunk 2 holds words 81 to 180 and contains the whole sentence 'detection of LSASS access relies on Sysmon Event ID 10'. Words 81 to 100 are marked as shared.">
  <div class="vis-caption">Words 81 to 100 are in both chunks. The sentence is cut in chunk 1, but it is complete in chunk 2.</div>
</div>

An overlap of 20 words keeps every passage of up to 21 words whole in at least one chunk. A longer sentence can still be cut, so make the overlap about as long as your sentences.

## Sentences are natural borders

The third method splits at full stops, question marks and exclamation marks, and puts a few sentences into each chunk. No sentence is ever cut, but the chunks differ in length. Compare the three rows of the picture:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_chunking_strategies.png" alt="An 800-word article cut in three ways. Fixed size gives 8 equal chunks. An overlap of 20 words gives 10 chunks that share their edges. Sentence-based cutting gives chunks of different lengths.">
  <div class="vis-caption">One article of 800 words, cut in three ways. Overlap needs ten chunks instead of eight, and sentence chunks have uneven lengths.</div>
</div>

The lab measures the price and the benefit on a text with 124 words and 7 sentences:

| Method | Chunks | Words stored | Whole sentences |
|:--|--:|--:|--:|
| Fixed, 60 words | 2 | 120 | 5 of 7 |
| Overlap, 60 and 15 words | 3 | 154 | 7 of 7 |
| Two sentences each | 4 | 124 | 7 of 7 |

Sentence chunks look best here, because the text is clean prose. Logs, tables and command lists have few full stops, so a fixed size with overlap is the safer choice for them. If a document has headings, cut there first.

> **Security angle:** In an advisory, the description of the flaw and the fix often stand in different paragraphs. If a cut separates them, a search for the CVE number finds the flaw, but not the fix, because the second chunk no longer names the CVE. A simple remedy is to write the title of the document into every chunk before you encode it.

> **Takeaway:** A search can only return what you cut. Keep each fact whole in one chunk, and use overlap or sentence borders to protect it.
