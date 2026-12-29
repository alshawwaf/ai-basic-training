# Stage 4 — Generative AI

You stop training models and start directing them. Four lessons take you from how a language model works to a retrieval-augmented assistant that answers from your own security documents.

You need one LLM API key for Lesson 4.3, the last exercise of Lesson 4.4 and the project, or a local Ollama model instead.

---

## Goal

Move from models that classify to models that *generate* — understand how LLMs work, use pre-trained models, call the Claude API, and build a RAG-based security assistant.

---

## The shift in thinking

Stages 1–3 were mostly about **discriminative models**: given input X, predict label Y.

Stage 4 is about **generative models**: given a prompt/context, *produce* meaningful text, code, or structured output.

| Stage 1–3 (Discriminative)      | Stage 4 (Generative)           |
|:--------------------------------|:-------------------------------|
| Input → label (0/1)             | Input → generated text         |
| Train from scratch on your data | Use massive pre-trained models |
| Evaluate with accuracy/AUC      | Evaluate with task performance |
| Small models (KBs–MBs)          | Large models (GBs–TBs)         |

---

## Lessons

| Lesson | Topic                                                      | What it covers                                                                      | Slides                                                 |
|:-------|:-----------------------------------------------------------|:------------------------------------------------------------------------------------|:-------------------------------------------------------|
| 4.1    | [How LLMs work](01_how_llms_work/README.md)                | Tokenisation, embeddings, attention and next-token prediction                       | [Light](01_how_llms_work/Lecture-14-How-LLMs-Work.pptx) · [Dark](01_how_llms_work/Lecture-14-How-LLMs-Work-dark.pptx) |
| 4.2    | [HuggingFace pre-trained models](02_huggingface/README.md) | Text classification, named entities and semantic search with no training            | [Light](02_huggingface/Lecture-15-HuggingFace.pptx) · [Dark](02_huggingface/Lecture-15-HuggingFace-dark.pptx)     |
| 4.3    | [Working with LLM APIs](03_llm_api/README.md)              | System prompts, JSON output and conversations with Claude, OpenAI, Gemini or Ollama | [Light](03_llm_api/Lecture-16-LLM-API.pptx) · [Dark](03_llm_api/Lecture-16-LLM-API-dark.pptx)             |
| 4.4    | [Retrieval-augmented generation](04_rag/README.md)         | Ground the answers in your own security documents to reduce hallucination           | [Light](04_rag/Lecture-17-RAG.pptx) · [Dark](04_rag/Lecture-17-RAG-dark.pptx)                     |

### Exercises of Lesson 4.1

| Exercise                                  | Lecture                                            | Lab                                              |
|:------------------------------------------|:---------------------------------------------------|:-------------------------------------------------|
| 1. Tokenisation: Text as Token IDs        | [Read](01_how_llms_work/1_tokenisation/lecture.md) | [Do](01_how_llms_work/1_tokenisation/handson.md) |
| 2. Embeddings: Tokens as Vectors          | [Read](01_how_llms_work/2_embeddings/lecture.md)   | [Do](01_how_llms_work/2_embeddings/handson.md)   |
| 3. Attention: Which Words Matter to Which | [Read](01_how_llms_work/3_attention/lecture.md)    | [Do](01_how_llms_work/3_attention/handson.md)    |

### Exercises of Lesson 4.2

| Exercise                                          | Lecture                                                      | Lab                                                        |
|:--------------------------------------------------|:-------------------------------------------------------------|:-----------------------------------------------------------|
| 1. Zero-Shot Classification                       | [Read](02_huggingface/1_zero_shot_classification/lecture.md) | [Do](02_huggingface/1_zero_shot_classification/handson.md) |
| 2. Sentence Embeddings                            | [Read](02_huggingface/2_sentence_embeddings/lecture.md)      | [Do](02_huggingface/2_sentence_embeddings/handson.md)      |
| 3. Semantic Search over a Security Knowledge Base | [Read](02_huggingface/3_semantic_search/lecture.md)          | [Do](02_huggingface/3_semantic_search/handson.md)          |

### Exercises of Lesson 4.3

| Exercise                   | Lecture                                           | Lab                                             |
|:---------------------------|:--------------------------------------------------|:------------------------------------------------|
| 1. Your First LLM API Call | [Read](03_llm_api/1_first_api_call/lecture.md)    | [Do](03_llm_api/1_first_api_call/handson.md)    |
| 2. System Prompt Design    | [Read](03_llm_api/2_system_prompts/lecture.md)    | [Do](03_llm_api/2_system_prompts/handson.md)    |
| 3. Structured JSON Output  | [Read](03_llm_api/3_structured_output/lecture.md) | [Do](03_llm_api/3_structured_output/handson.md) |
| 4. Multi-Turn Conversation | [Read](03_llm_api/4_conversation/lecture.md)      | [Do](03_llm_api/4_conversation/handson.md)      |

### Exercises of Lesson 4.4

| Exercise                              | Lecture                                  | Lab                                    |
|:--------------------------------------|:-----------------------------------------|:---------------------------------------|
| 1. Document Chunking                  | [Read](04_rag/1_chunking/lecture.md)     | [Do](04_rag/1_chunking/handson.md)     |
| 2. Retrieval: Finding Relevant Chunks | [Read](04_rag/2_retrieval/lecture.md)    | [Do](04_rag/2_retrieval/handson.md)    |
| 3. The Full RAG Pipeline              | [Read](04_rag/3_rag_pipeline/lecture.md) | [Do](04_rag/3_rag_pipeline/handson.md) |

### Project and data

- [security_assistant.py](project/security_assistant.py): a RAG-based assistant that answers questions about CVEs and threat intelligence.
- [Security document corpus](data/README.md): 31 reference documents for search and RAG practice, listed one by one.

---

## Setup

```bash
pip install transformers anthropic openai google-genai ollama numpy pandas sentence-transformers
```

Lesson 4.3, the last exercise of Lesson 4.4 and the project use [llm_client.py](llm_client.py), which auto-detects whichever key you have set.
You only need **one** of these. To work without a key, run a local model with Ollama, as shown in [Lesson 4.3](03_llm_api/README.md).

| Provider           | Environment variable | Where to get a key                                                   |
|:-------------------|:---------------------|:---------------------------------------------------------------------|
| Claude (Anthropic) | `ANTHROPIC_API_KEY`  | [Claude Console](https://platform.claude.com)                        |
| OpenAI             | `OPENAI_API_KEY`     | [OpenAI platform](https://platform.openai.com)                       |
| Gemini (Google)    | `GOOGLE_API_KEY`     | [Google AI Studio](https://aistudio.google.com), free tier available |

The model names are set in [llm_client.py](llm_client.py): `claude-sonnet-4-6`, `gpt-6-luna` and `gemini-3.5-flash-lite`. Vendors retire models regularly, so if a call says the model does not exist, take a current name from the vendor's list: [Claude](https://platform.claude.com/docs/en/models/overview), [OpenAI](https://developers.openai.com/api/docs/models), [Gemini](https://aistudio.google.com/docs/models).

```bash
# Windows (Command Prompt)
set ANTHROPIC_API_KEY=your-key-here

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY = "your-key-here"

# macOS and Linux
export ANTHROPIC_API_KEY=your-key-here
```

The **Run** button of the training site never passes a key on, so start these scripts in your own terminal.

**Start here**

- [Lesson 4.1: How LLMs work](01_how_llms_work/README.md)
- After the project, go on to [Stage 5: Check Point AI security](../stage5_cp_ai_security/README.md)
