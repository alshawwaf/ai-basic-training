# The Full RAG Pipeline

Ask a language model for your company's ransomware procedure, and it will write one. It will be fluent and general, and it will not be yours. The model has never seen your runbook. **Retrieval-augmented generation**, or RAG, finds the right pages first and puts them into the prompt. The model then answers from what it can read.

## Three stages, two of them built already

| Stage | What goes in | What happens | What comes out |
|:--|:--|:--|:--|
| Retrieve | The question | The search finds the nearest chunks | The top 3 chunks |
| Augment | Chunks and question | Code writes both into one prompt | A longer prompt |
| Generate | The prompt | The model reads it and writes | An answer with sources |

You know the first stage from the step Retrieval and the last one from the lesson Working with LLM APIs. Only the middle is new, and it is a few lines of code. Follow the question through the picture:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_rag_pipeline.png" alt="The path of the question 'How do I detect Mimikatz?'. Stage 1, retrieve, compares it with the vector index. Stage 2, augment, puts the best chunks into the system prompt. Stage 3, generate, lets the model answer from them: 'To detect Mimikatz, monitor LSASS memory access via Sysmon Event ID 10'.">
  <div class="vis-caption">One question on its way through the pipeline. The knowledge is in the index, not in the model, so the model never has to be trained on your documents.</div>
</div>

This gives you a practical advantage. When a runbook changes, you encode its chunks again, and the next answer uses the new text.

## The prompt carries the evidence and the rules

Here is the core of the prompt from the lab. Look at the order: first the rules, then the evidence with a source name on every chunk.

```python
return (
    "You are a security analyst assistant.\n"
    "Answer the user's question using ONLY the information in the context below.\n"
    "If the answer is not in the context, say "
    "'I don't have that information in my knowledge base.'\n"
    "Always cite which [Source: ...] you used.\n"
    "Keep the answer under 150 words.\n\n"
    f"CONTEXT:\n{context}"
)
```

Each rule has a purpose. "ONLY" keeps the model from mixing in half-remembered facts. The sentence for "I don't have that" gives it a way out, so it need not guess. The source names let a reader check the answer.

These are instructions, not guarantees. They [make invented answers rarer, but not impossible](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations).

## The answer is only as good as the chunks

The lab asks: "What Sysmon event ID should I monitor for credential dumping attacks?" This is what the search returns:

| Rank | Score | Chunk from | Holds the answer? |
|--:|--:|:--|:--|
| 1 | 0.48 | lateral_movement | no |
| 2 | 0.45 | mimikatz, second part | no |
| 3 | 0.43 | mimikatz, first part | yes, Event ID 10 |

With only the best chunk, the model has two choices: admit that it does not know, or guess. With three chunks it can answer. So when an answer is wrong, read the retrieved chunks before you change the prompt or the model.

More chunks are not always better. Every chunk costs tokens on every question, and unrelated text can distract the model. In the lab, three chunks add 80 to 120 words to each question.

## What RAG changes, and what it does not

| | Model alone | With RAG |
|:--|:--|:--|
| Knows your internal documents | no | yes, if they are indexed |
| Knows last week's advisory | no | yes, once it is indexed |
| Can name its source | not one of yours | yes, chunk by chunk |
| Can still be wrong | yes | yes, but you can check it |

RAG brings facts to the model. It does not teach the model a new skill, a tone or a file format. For these you change the prompt first, and fine-tuning is the last resort.

> **Security angle:** Whoever can write into the knowledge base can write into the prompt. In a [2024 study](https://arxiv.org/abs/2402.07867), five planted texts per question were enough to steer 90% of the attacked questions, in a store with millions of texts. An open wiki is such a door, and so is an indexed mailbox. Ask a customer who may add documents, and what inspects the retrieved text before the model reads it.

> **Takeaway:** RAG gives the model your pages to read, so it can answer from them and name the source. The quality of the search and the trust in the documents decide what the answer is worth.
