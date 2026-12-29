# RAG (Retrieval-Augmented Generation)

Find the right passages first, then ask the model to answer from them only. That gives current, checkable answers from your own documents.

**Data to practise on:** [Security document corpus](../data/README.md)

---

## The problem RAG solves

Claude is powerful, but it has two limitations:

1. **Knowledge cutoff** — it doesn't know about CVEs published after its training date
2. **No internal knowledge** — it doesn't know your organisation's runbooks, policies, or past incidents

RAG (Retrieval-Augmented Generation) solves both by **retrieving relevant documents** and **injecting them into the prompt** before asking the question.

---

## How RAG works

```mermaid
flowchart TD
    subgraph INDEXING ["INDEXING (done once)"]
        D1["Your Documents\n(CVEs, runbooks, reports)"] --> C["Split into Chunks\n~100 words each"]
        C --> E["Embed each Chunk\n(convert to vector)"]
        E --> VDB["Vector Store\n(chunks + embeddings)"]
    end

    subgraph QUERYING ["QUERYING (at runtime)"]
        Q["User Question"] --> QE["Embed Question\n(same model)"]
        QE --> SIM["Find Most Similar\nChunks (cosine similarity)"]
        VDB --> SIM
        SIM --> CTX["Top 3 Chunks\n(retrieved context)"]
    end

    subgraph GENERATION ["GENERATION"]
        CTX --> PROMPT["Build Prompt:\nContext + Question"]
        Q --> PROMPT
        PROMPT --> LLM["LLM"]
        LLM --> ANS["Grounded Answer\n(cites your docs)"]
    end

    style ANS fill:#5cb85c,color:#fff
    style VDB fill:#5bc0de,color:#fff
```

1. **Index, once:** split the documents into chunks, embed each chunk and store the vectors.
2. **Retrieve, per question:** embed the question with the same model and find the most similar chunks.
3. **Generate:** put those chunks and the question into one prompt, so the answer can cite your documents.

---

## The components

### Chunking

Say you have loaded a CVE advisory as a long string of text. The embedding model used below reads at most 256 tokens and ignores the rest without a warning. In security text, that is only about 115 to 185 words. So you split the advisory into pieces of about 100 words before encoding. With an overlap of 20 words, a sentence of up to 21 words is always whole in at least one piece:

```python
def chunk_text(text, chunk_size=100, overlap=20):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunks.append(' '.join(words[i:i + chunk_size]))
    return chunks
```

### Embedding

Now you have a list of chunks. Convert each one to a vector. Chunks that discuss similar topics will end up close together in this vector space — which is what makes retrieval possible:

```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(chunks)   # shape: (num_chunks, 384)
```

### Retrieval

A user asks a question. Encode it into the same vector space, then find the chunks whose vectors are closest to the question vector:

```python
from sklearn.metrics.pairwise import cosine_similarity

def retrieve(question, embeddings, chunks, k=3):
    q_vec = model.encode([question])
    similarities = cosine_similarity(q_vec, embeddings)[0]
    top_k = similarities.argsort()[-k:][::-1]
    return [chunks[i] for i in top_k]
```

### Generation

You now have the 3 closest chunks. Paste them into the LLM's prompt alongside the question. The prompt tells the model to answer from that material and not from its training:

```python
context = "\n\n".join(retrieved_chunks)
prompt = f"""Based on the following context only, answer the question.
If the answer is not in the context, say so.

Context:
{context}

Question: {question}"""
```

---

## Why "based on the context only" matters

Without this instruction, Claude might blend its pre-training knowledge with the documents, making it hard to know where the answer came from. Grounding the answer in your documents gives you:

- Attributable answers (you can verify the source)
- Answers based on your own policies, not on general advice
- Less hallucination

It is an instruction, not a guarantee: techniques like this one [reduce hallucinations but do not eliminate them](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations). The answer can also only be as good as the retrieved chunks, so check the source it cites.

---

## What to notice when you run it

1. The chunking: how many chunks does each document produce?
2. The retrieval: does the right chunk come back for each question?
3. The grounding: does the answer cite its source, and does the model say so when the documents do not hold the answer?
4. Compare: the answer with context and the answer without it

---

## Workshop

You will build a complete RAG pipeline from scratch. Starting from raw documents, you chunk them, encode them, retrieve the relevant chunks for a query, and let the LLM answer from those chunks.

Start with the lecture [Vector databases](0_vector_databases/lecture.md): why they exist and how they work. It has no lab. Then work through the exercises in order, because each one is a component of the final pipeline.

### Exercises

| # | Lecture | Lab | Solution | What you do |
|:--|:--|:--|:--|:--|
| 1 | [Document chunking](1_chunking/lecture.md) | [Lab](1_chunking/handson.md) | [Script](1_chunking/solution_chunking.py) | Compare fixed-size, overlapping and sentence chunks |
| 2 | [Retrieval](2_retrieval/lecture.md) | [Lab](2_retrieval/handson.md) | [Script](2_retrieval/solution_retrieval.py) | Encode the chunks and return the top matches by cosine similarity |
| 3 | [The full RAG pipeline](3_rag_pipeline/lecture.md) | [Lab](3_rag_pipeline/handson.md) | [Script](3_rag_pipeline/solution_rag_pipeline.py) | Retrieve, build the augmented prompt and generate an answer |

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Setup

```powershell
pip install sentence-transformers

# Exercise 3 only: the package of your LLM provider and one API key
pip install anthropic
$env:ANTHROPIC_API_KEY = "your-key-here"
```

The [lesson 4.3 index](../03_llm_api/README.md) lists the package and the setting for every provider, and the commands for the Command Prompt, macOS and Linux. The **Run** button of the training site never passes a key on, so start exercise 3 in your own terminal.

### Run an exercise

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage4_genai/04_rag/1_chunking/solution_chunking.py
```

### Tips

- Exercises 1 and 2 need no API key. They run locally.
- Exercise 3 needs an API key, or a local Ollama model, for the generation step.
- The same security topics are used throughout all three exercises.

**Next: the stage project**

- [security_assistant.py](../project/security_assistant.py), a RAG-based security assistant to extend with your own CVE data. It adds a keyword search to the vector search, because the embedding model alone mixes up CVE numbers
- Then [Stage 5: Check Point AI security](../../stage5_cp_ai_security/README.md)
- Back to [Stage 4](../README.md)
