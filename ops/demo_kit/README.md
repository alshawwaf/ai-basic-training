# Security Analyst Assistant — Demo Kit

This is a packaged version of the Stage 4 Security Analyst Assistant designed for customer demonstrations. It shows how Retrieval-Augmented Generation (RAG) can give SOC analysts quick, source-grounded answers to security questions — with a lower risk of hallucination than a raw LLM.

## What's in the Kit

| File | Purpose |
|------|---------|
| `demo_assistant.py` | The RAG assistant application (Stage 4 capstone) |
| [`curriculum/stage4_genai/data/`](../../curriculum/stage4_genai/data/) | The retrieval corpus, shared with Stage 4: 31 documents (CVE advisories, threat actor profiles, runbooks, detection guides, Check Point products) |
| `demo_script.md` | A 5-minute customer-facing presentation script |
| `architecture.md` | One-page RAG architecture explainer for technical buyers |
| `demo_queries.md` | 10 pre-built demo queries with expected behaviour notes |

## Prerequisites

- **Python 3.10+**
- **One API key** (set as an environment variable):
  - `ANTHROPIC_API_KEY` — for Claude models, or
  - `OPENAI_API_KEY` — for GPT models, or
  - `GOOGLE_API_KEY` — for Gemini models. On the free tier Google uses what you send to improve its products, so do not use it with customer documents
- **pip packages:**
  ```
  pip install sentence-transformers numpy
  ```
  and the package of your provider:
  ```
  pip install anthropic       # Claude
  pip install openai          # GPT
  pip install google-genai    # Gemini
  ```

## Quick Start

1. Set your API key, in the terminal in which you start the assistant:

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

2. Run the assistant:

   ```bash
   python demo_assistant.py
   ```

The assistant will automatically load and embed every `.md` file in the `curriculum/stage4_genai/data/` folder (except its README), then present an interactive prompt where you can ask security questions.

## How to Customise

**Add your own documents:** Drop any `.md` file into the `curriculum/stage4_genai/data/` folder. The assistant chunks and embeds documents at startup, so new files are picked up automatically on the next run. Good candidates include:

- Internal runbooks and playbooks
- Threat intelligence reports
- Vulnerability advisories (CVE write-ups)
- Compliance control descriptions

**Swap the LLM provider:** Change the API key environment variable to switch between Claude, GPT, or Gemini. No code changes needed.

**Adjust retrieval:** Edit these parameters in `demo_assistant.py`: `top_k` (how many documents the model gets, 3), `chunk_size` (the largest part that is searched, 120 words) and `max_words` (a longer document is not handed over whole, only its best parts, 1,500 words). After a change, run the questions in `demo_queries.md` again.
