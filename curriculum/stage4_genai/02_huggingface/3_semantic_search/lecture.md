# Semantic Search

An analyst types "how to stop credential theft" into the knowledge base. The right article explains Mimikatz, "plaintext passwords and NTLM hashes", and never uses the word "theft". Keyword search returns nothing. **Semantic search** compares meanings instead of strings, and it puts that article first.

## Do the slow work once

A semantic search engine works in two phases. In the first, the model encodes every document and keeps the vectors. This collection of vectors is the **index**. In the second, it encodes only the question and compares it with the index. The picture shows both:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_search_two_phase.png" alt="Two rows. Phase 1, indexing, runs once: documents go through model.encode and become an embedding matrix with N rows of 384 numbers. Phase 2, query, runs at every search: the question is encoded, compared with the matrix by cosine similarity, and the best results come back.">
  <div class="vis-caption">Phase 1 runs once for each version of the documents, phase 2 at every search. A real system saves the matrix on disk; the lab keeps it in memory.</div>
</div>

The comparison itself is quick. In a test for this lesson, one question against 10,000 vectors took about 0.06 seconds on a CPU. The search itself fits into three lines:

```python
query_vector = model.encode([query])                        # (1, 384)
scores = cosine_similarity(query_vector, doc_vectors)[0]    # one per document
best = np.argsort(scores)[::-1][:3]                         # the three highest
```

## Meaning and exact strings need different tools

Here is the question from the start, asked in both ways against the six documents of the lab. Compare what each side finds:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_keyword_vs_semantic.png" alt="Two panels for the question how to stop credential theft. Keyword search finds 0 of 6 documents, because no text contains both words. Semantic search returns Mimikatz Credential Theft with 0.4074, Phishing Email Analysis with 0.1931 and Lateral Movement Detection with 0.1570.">
  <div class="vis-caption">Real results for the six documents of the lab. Semantic search puts the right document first, but places 2 and 3 do not answer the question.</div>
</div>

Now the other way round. Take 20 lines such as "CVE-2021-44228: remote code execution in Apache Log4j" and search for the number alone. Keyword search puts the right line first 20 times out of 20. We tested this with three different lists, and semantic search got 1, 2 or 3 of the 20 right. A number says very little to a model that learned from sentences.

| | Keyword search | Semantic search |
|:--|:--|:--|
| Compares | strings | topics |
| Good for | CVE numbers, IP addresses, hashes, host names | questions in your own words |
| Typical failure | misses the same thing said differently | returns something even when nothing fits |

Many products run both and merge the two lists. This is called **hybrid search**.

## A search always answers

Semantic search ranks what it has. Ask the lab's knowledge base for "best pizza restaurants nearby" and it still returns a best match, the article on network segmentation, with a score of 0.11. You need a **minimum score**, below which the search says "nothing found".

Which number? For this lesson we asked 18 questions that the six documents answer and 8 that they do not. The right document came first for 17 of the 18.

| Minimum score | Right documents kept | Off-topic questions answered |
|:--|--:|--:|
| 0.1 | 17 of 18 | 4 of 8 |
| 0.2 | 17 of 18 | 0 of 8 |
| 0.4 | 9 of 18 | 0 of 8 |

Here 0.2 works well and 0.4 hides half of the good answers. With another model or other documents the best number changes, so test it with questions whose answers you know.

What you encode matters as much. The ransomware playbook never says "ransomware" in its text, only in its title. The question "what should I do when ransomware hits?" scores 0.23 against the text alone and 0.62 against title and text together.

> **Security angle:** The search itself knows nothing about access rights. If HR files and runbooks share one index, a question in plain words can bring up a passage that the person may not open. Ask the customer whether the search checks permissions for each result. Ask also who can add documents, because a planted text that fits a common question can rank high.

<!-- keeps the two boxes apart -->

> **Takeaway:** Semantic search encodes the documents once and compares every question with them by meaning. Keep keyword search for exact strings, and set a minimum score so that the system can say "nothing found".
