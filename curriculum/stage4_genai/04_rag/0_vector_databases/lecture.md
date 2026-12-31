# Vector Databases

A new incident lands on your screen, and you want every old ticket that looks like it. There are ten million of them, and each analyst used different words. A keyword search misses most of the matches, and comparing the ticket with all the others takes too long. A **vector database** stores one vector for each text and finds the nearest ones fast.

You know the two ingredients. The lesson HuggingFace Pre-trained Models turned sentences into vectors and compared them with cosine similarity. What is new here is the store. It is the first part of **retrieval-augmented generation**, or RAG: a program finds the right texts, and a language model answers from them.

## A document is whatever should come back as one hit

In a vector database, a "document" is one piece of text that you want to find. It is rarely a whole file:

| What you have | What you store as one document |
|:--|:--|
| A 200-page response playbook | One section or a few paragraphs |
| A SOC ticket | Summary and description together |
| A chat channel | One message |
| A knowledge-base article | Each section, with the title of the article |

Choose the size by asking what you would like to read as a search result. A whole playbook is too much, and a single sentence is often too little. The next step, Document Chunking, is about this choice.

## Index once, then search as often as you like

Every document goes through the embedding model once. The result is a list of numbers, 384 of them for the model in this lesson, and it acts like a position on a map. Texts about the same topic land near each other, although nobody labelled them. The picture shows the idea with three groups:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_vector_db_index.png" alt="A map with twelve documents as points. Five threat documents form a group on the left, four network documents a group on the right, and three unrelated documents a group at the bottom.">
  <div class="vis-caption">Indexing: each document becomes a point. The positions are drawn by hand to show the idea. Real vectors have 384 numbers, and their groups are less tidy.</div>
</div>

A search puts the question on the same map, with the same model. The database returns the *k* nearest documents:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_vector_db_search.png" alt="The same map. A star marks the question 'How do I detect ransomware on a host?' inside the threat group. Rings mark the three nearest documents, numbered 1 to 3.">
  <div class="vis-caption">Searching: the star is the question, and the rings mark its three nearest documents. The value d is the distance on this hand-drawn map.</div>
</div>

Customers may name Pinecone, Qdrant, Weaviate, Chroma, or pgvector, an extension for PostgreSQL. Function names differ, but two calls do the work: one writes a vector, the other finds the nearest.

```python
# index: once per document
vec = model.encode("Ransomware encrypted the file server")
db.upsert(id="ticket-4291", vector=vec, metadata={"severity": "high"})

# search: once per question
q = model.encode("How do I detect ransomware on a host?")
hits = db.search(vector=q, top_k=3)
```

The metadata travels with the vector. It lets you filter by severity, date or customer before the similarity counts.

## Meaning finds other words, keywords find names

A keyword search for "ransomware" finds none of the texts below. These are their real similarities to that word, measured with `all-MiniLM-L6-v2`:

| Text | Similarity |
|:--|--:|
| Files were encrypted and a ransom note appeared | 0.66 |
| Encryption malware demanding bitcoin payment | 0.59 |
| Cryptolocker variant detected on host | 0.27 |
| Recipe for chocolate cake | 0.13 |

Look at the third row. Cryptolocker is a ransomware family, but this small model hardly knows the name. CVE numbers, host names and hashes have the same problem. Many systems therefore run both searches and merge the results, which is called **hybrid search**.

## Fast, because it does not compare everything

One vector of this model needs 384 × 4 bytes, about 1.5 kB. Ten million tickets need about 15 GB, and comparing a question with every one of them is slow. So the database builds an index of neighbours and checks only a small part of the vectors. This is an **approximate** search: much faster, and now and then it misses a close match.

For a few thousand texts you need none of this. The labs keep the vectors in a plain array. And if the question is exact, such as "all logins of this user since Monday", an ordinary database or your SIEM is the right tool.

> **Security angle:** Treat the vectors like the texts they came from. Researchers rebuilt 92% of short texts, 32 tokens long, exactly from their vectors ([Vec2Text, 2023](https://arxiv.org/abs/2310.06816)). Ask a customer who may read the vector database, and whether a search checks the access rights of the original document. If it does not, one chatbot question can return a passage from the HR folder. OWASP lists this risk as [Vector and Embedding Weaknesses](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/), number 9 in its 2026 list.

> **Takeaway:** A vector database finds texts that mean something similar, even if they share no word with the question. The model supplies the meaning, and the database supplies the speed.
