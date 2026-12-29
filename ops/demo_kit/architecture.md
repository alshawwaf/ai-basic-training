# RAG Architecture: Security Analyst Assistant

## What is RAG?

Retrieval-Augmented Generation (RAG) is an architecture that grounds LLM responses in retrieved source documents rather than relying solely on the model's training data. It combines the reasoning ability of a large language model with the accuracy of a curated knowledge base.

**Why not just use a raw LLM?** General-purpose LLMs hallucinate. They generate plausible-sounding answers that may contain fabricated event IDs, incorrect MITRE mappings, or outdated remediation steps. In security operations, a wrong answer is worse than no answer.

**Why not just use keyword search?** Search engines return documents, not answers. An analyst searching for "detect lateral movement" gets a list of links — they still have to read, cross-reference, and synthesise. RAG does that synthesis automatically.

## The 4-Stage Pipeline

| Stage | What Happens | Technology |
|-------|-------------|------------|
| 1. Chunk | Source documents are split by section into small parts of at most 120 words; each part carries its document's title | Python text splitter |
| 2. Embed | Each chunk is converted to a dense vector (384-dimensional) | `sentence-transformers` (`all-MiniLM-L6-v2`) |
| 3. Retrieve | The user query is embedded and compared against all chunk vectors using cosine similarity; the 3 documents with the closest chunks are returned whole (of a document over 1,500 words, only its best chunks) | `numpy` cosine similarity |
| 4. Generate | Retrieved documents are injected into the LLM prompt as context; the prompt tells the model to answer only from those documents | Claude, GPT, or Gemini via API |

## Data Flow

```
User query
    |
    v
[Embed query] --> [Cosine similarity search against chunk vectors]
                          |
                          v
            [Documents of the best chunks retrieved]
                          |
                          v
            [System prompt + retrieved documents + user query]
                          |
                          v
                  [LLM generates grounded answer]
                          |
                          v
                  Answer returned to user
```

## Security Considerations

| Concern | How RAG Addresses It |
|---------|---------------------|
| Data residency | Documents and embeddings are stored on the host machine, and nothing is sent to third parties for indexing. With a cloud LLM, the question and the retrieved documents are sent to its provider for each answer. |
| Model training | The paid APIs of Claude, GPT and Gemini do not train on your inputs by default; check the current terms of your contract. The free tier of Gemini is different: Google uses what you send to improve its products. |
| Air-gapped deployment | Replace the cloud LLM with Ollama running a local model (e.g. Llama 3, Mistral). The entire pipeline runs offline. |
| Access control | The retrieval layer can be extended with document-level permissions so users only retrieve documents they are authorised to see. |

## Production Scaling Path

| Component | Demo (Current) | Production |
|-----------|---------------|------------|
| Vector store | In-memory numpy array | Chroma, Qdrant, or Weaviate |
| Embedding model | `all-MiniLM-L6-v2` (384-dim) | `bge-large-en-v1.5` (1024-dim) or domain-fine-tuned model |
| Retrieval | Cosine similarity, top-k | Hybrid search (dense + BM25) with cross-encoder reranking |
| Corpus size | 31 documents | Thousands of runbooks, threat reports, and advisories |
| Interface | CLI | Web UI with authentication, audit logging, and citation links |
