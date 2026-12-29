# The Full RAG Pipeline

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_rag_pipeline.py](solution_rag_pipeline.py).

---

## What you will learn

- How to combine retrieval and generation into a complete RAG pipeline
- How to inject retrieved context into the LLM prompt
- How RAG lowers the risk of hallucination by grounding answers in real documents
- The difference between RAG answers and pure LLM answers

---

## Concept: RAG architecture

You have already built two of the three pieces: [exercise 1](../1_chunking/lecture.md) turned each document into chunks, and [exercise 2](../2_retrieval/lecture.md) returned the top-k chunks for a query. This exercise adds the third piece: it hands those chunks to an LLM, the one you called in Lesson 4.3, which writes a grounded answer.

The key insight: the LLM does not memorise your security knowledge. It reads it at inference time, injected as context. This means:

- The knowledge base can be updated without retraining
- The model can cite the chunks it was given
- You can check every answer against the retrieved text

**Full RAG pipeline — three stages**

|   # | Stage        | Input                                         | Operation                                                          | Output                  |
|----:|:-------------|:----------------------------------------------|:-------------------------------------------------------------------|:------------------------|
|   1 | **Retrieve** | user question (`"How do I detect Mimikatz?"`) | `model.encode(query)` → cosine similarity against the vector index | top-k chunk texts       |
|   2 | **Augment**  | retrieved chunks                              | inject them into the system prompt under a `CONTEXT:` heading      | augmented system prompt |
|   3 | **Generate** | augmented prompt + user question              | LLM reads the context and answers                                  | grounded answer         |

When a document changes, encode its chunks again so that the index is current. The next call then uses the new content. The LLM itself needs no retraining.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_rag_pipeline.png" alt="A pipeline diagram. A grey box with the user question 'How do I detect Mimikatz?' leads to a cyan box '1. RETRIEVE: encode(query), cosine vs index'. Below it a grey box 'Vector index' lists three chunks with their vectors. An arrow leads on to an orange box '2. AUGMENT: inject top-k chunks into system prompt CONTEXT:', and from there down to a green box '3. GENERATE: LLM answers using ONLY the injected context, grounded answer'. A dashed box at the bottom shows an example answer: 'To detect Mimikatz, monitor LSASS memory access via Sysmon Event ID 10...'.">
  <div class="vis-caption">The full RAG pipeline as a single diagram. Retrieval pulls the relevant chunks, augmentation injects them into the system prompt, and generation produces an answer from those chunks. The model itself is never retrained — the knowledge lives entirely in the vector index.</div>
</div>

---

## Concept: The augmented prompt

```python
context = "\n\n".join([f"[Source: {doc_id}]\n{chunk}" for score, doc_id, chunk in results])

system = f"""You are a security analyst assistant.
Answer the user's question using ONLY the information in the context below.
If the answer is not in the context, say 'I don't have that information in my knowledge base.'
Always cite which [Source: ...] you used.
Keep the answer under 150 words.

CONTEXT:
{context}"""
```

The context section is the retrieved chunks. The LLM sees both the original question and the retrieved knowledge.

**The augmented prompt — what the LLM actually sees**

```text
SYSTEM
  You are a security analyst assistant.
  Answer the user's question using ONLY the information in the context below.
  If the answer is not in the context, say 'I don't have that information in my knowledge base.'
  Always cite which [Source: ...] you used.
  Keep the answer under 150 words.

  CONTEXT:
  [Source: mimikatz]
  Mimikatz extracts plaintext passwords and NTLM hashes from Windows LSASS memory. ...
  Detection: monitor LSASS memory access by non-system processes using Sysmon Event ID 10. ...

  [Source: lateral_movement]
  Lateral movement detection: SMB anomalies (Event 4624 type 3), unusual RDP, PsExec/WMI execution. ...

  [Source: ransomware]
  Ransomware incident response phases: Phase 1 (0-30 min): confirm indicators, find Patient Zero, ...

USER
  How do I detect Mimikatz?

ASSISTANT
  (the model's answer, drawn from the chunks above)
```

These are the three chunks that lab 3 retrieves for this question, shortened here. They live inside the system prompt, and the user question is unchanged. This is how the model can answer questions about your private data, although it was never trained on any of it. The answer can only be as good as the retrieved chunks.

---

## Concept: RAG vs pure LLM

|                             | Pure LLM               | RAG                                                     |
|:----------------------------|:-----------------------|:--------------------------------------------------------|
| Knowledge source            | Training data (fixed)  | Your documents (updateable)                             |
| Hallucination risk          | Higher                 | Lower, not zero                                         |
| Cites sources               | None of your documents | Can be instructed to                                    |
| Domain specificity          | General                | As specific as your KB                                  |
| Answers about recent events | No (cutoff date)       | Yes (if KB is current)                                  |
| Text sent per question      | The question           | The question plus the chunks (80 to 120 words in lab 3) |

RAG is a common design for AI assistants over private or changing knowledge.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_rag_vs_llm.png" alt="A comparison table with the columns 'Pure LLM' and 'RAG'. Knowledge source: training data (frozen) against your KB (updateable). Hallucination risk: higher against lower (grounded). Cites sources: no against can be instructed to. Answers about new events: no (cutoff date) against yes (if KB current). Domain specificity: general against as specific as KB.">
  <div class="vis-caption">Why teams reach for RAG. The pure LLM only knows what was in its training data — anything newer or anything private is invisible to it. RAG closes that gap by handing the model the relevant document chunks at inference time, so the answer can come from your own, current documentation.</div>
</div>

---

## What each task asks you to do

### Task 1: Build the augmented prompt

For a query, retrieve top-3 chunks and format them as context. Print the full system prompt that would be sent to the LLM.

### Task 2: Full RAG call

Send the augmented prompt + user query to the LLM. Print the response. Compare it to a no-context call (pure LLM).

### Task 3: 3 question Q&A session

Ask 3 security questions through the full RAG pipeline. For each, show which chunks were retrieved and the final answer.

### Task 4: Out-of-scope question (bonus)

Ask a question whose answer is NOT in the knowledge base. Observe whether the model says that it does not have that information, or invents an answer.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
