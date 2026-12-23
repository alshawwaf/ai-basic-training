# Stage 4 — Generative AI

## Goal
Move from models that classify to models that *generate* — understand how LLMs work, use pre-trained models, call the Claude API, and build a RAG-based security assistant.

---

## The Shift in Thinking

Stages 1–3 were all about **discriminative models**: given input X, predict label Y.

Stage 4 is about **generative models**: given a prompt/context, *produce* meaningful text, code, or structured output.

| Stage 1–3 (Discriminative) | Stage 4 (Generative) |
|---------------------------|----------------------|
| Input → label (0/1) | Input → generated text |
| Train from scratch on your data | Use massive pre-trained models |
| Evaluate with accuracy/AUC | Evaluate with task performance |
| Small models (KBs–MBs) | Large models (GBs–TBs) |

---

## What You'll Build

- **Lesson 4.1** — Understand tokens, embeddings, and how LLMs predict next tokens
- **Lesson 4.2** — Use HuggingFace pipelines for NLP tasks (no training needed)
- **Lesson 4.3** — Call the Claude API to build a threat intelligence assistant
- **Lesson 4.4** — RAG: feed the model your own documents for accurate, grounded answers
- **Project** — A working security analyst assistant that answers questions about CVEs and threat reports

---

## Lessons

### Lesson 4.1 — [How LLMs Work](01_how_llms_work/README.md)
Tokenisation, embeddings, and next-token prediction — the machinery behind ChatGPT/Claude.

### Lesson 4.2 — [HuggingFace Pre-trained Models](02_huggingface/README.md)
Use transformer models out-of-the-box for text classification, NER, and summarisation.

### Lesson 4.3 — [The Claude API](03_llm_api/README.md)
Build a conversational threat intelligence assistant using Anthropic's Claude.

### Lesson 4.4 — [Retrieval-Augmented Generation](04_rag/README.md)
Ground the model's answers in your own security documents to reduce hallucination.

### Project — [Security Analyst Assistant](project/security_assistant.py)
A full RAG-based assistant that answers questions about CVEs and threat intelligence.

---

## Setup

```bash
pip install transformers anthropic openai google-genai numpy pandas sentence-transformers
```

All scripts use [llm_client.py](llm_client.py) which auto-detects whichever key you have set.
You only need **one** of these:

| Provider | Environment Variable | Where to get it |
|----------|---------------------|-----------------|
| Claude (Anthropic) | `ANTHROPIC_API_KEY` | console.anthropic.com |
| OpenAI | `OPENAI_API_KEY` | platform.openai.com |
| Gemini (Google) | `GOOGLE_API_KEY` | aistudio.google.com (free) |

Set it in the terminal in which you start the script:

```powershell
# Windows, PowerShell
$env:ANTHROPIC_API_KEY="your-key-here"
```

```bat
rem Windows, Command Prompt
set ANTHROPIC_API_KEY=your-key-here
```

```bash
# Mac/Linux
export ANTHROPIC_API_KEY="your-key-here"
```

The **Run** button of the training site never passes a key on, so start these scripts in your own terminal.
