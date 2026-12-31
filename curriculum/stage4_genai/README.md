# Stage 4: Generative AI

Until now your models sorted things: attack or benign, this digit or that one. A language model writes. In this stage you stop training models and start directing large ones that somebody else has trained. You end with an assistant that answers from security documents.

It builds on stage 3: weights, loss and training explain where a language model comes from.

## What you can do afterwards

- Explain how a language model turns text into tokens and predicts the next one.
- Run ready-made models on your own computer, without training them.
- Call a language model from Python and get answers a program can read.
- Build a system that finds the right passages first and then answers from them (RAG).
- Give a model tools, run the agent loop yourself and write a small server for tools.

## What changes from stages 1 to 3

| | Stages 1 to 3 | Stage 4 |
|:--|:--|:--|
| Output | A label or a number | Text, code or structured data |
| Training | You train on your own data | Somebody else has done it |
| Test | Accuracy, recall, AUC | How well the task is done |

## The five lessons

9 hours together.

| Lesson | What you do | Time | Slides |
|:--|:--|:--|:--|
| 4.1 [How LLMs Work](01_how_llms_work/README.md) | Follow a sentence through tokens, embeddings and attention | 90 min | [Light](01_how_llms_work/Lecture-14-How-LLMs-Work.pptx) · [Dark](01_how_llms_work/Lecture-14-How-LLMs-Work-dark.pptx) |
| 4.2 [HuggingFace Pre-trained Models](02_huggingface/README.md) | Sort logs, search by meaning and check where a model file comes from | 105 min | [Light](02_huggingface/Lecture-15-HuggingFace.pptx) · [Dark](02_huggingface/Lecture-15-HuggingFace-dark.pptx) |
| 4.3 [Working with LLM APIs](03_llm_api/README.md) | Write system prompts, get JSON, hold a conversation and choose a model | 105 min | [Light](03_llm_api/Lecture-16-LLM-API.pptx) · [Dark](03_llm_api/Lecture-16-LLM-API-dark.pptx) |
| 4.4 [Retrieval-Augmented Generation](04_rag/README.md) | Let a model answer from your documents | 120 min | [Light](04_rag/Lecture-17-RAG.pptx) · [Dark](04_rag/Lecture-17-RAG-dark.pptx) |
| 4.5 [Tool Calling and Agents](05_agents/README.md) | Write a tool, run the agent loop and build a small tool server | 120 min | No deck yet |

## The project: a security analyst assistant

[security_assistant.py](project/security_assistant.py) answers questions about vulnerabilities, attack techniques and incident response. It searches by meaning and by keyword, because meaning alone mixes up CVE numbers. Start it with `--interactive` to ask your own questions.

To extend it, take texts from the [31 security documents](data/README.md) of the course.

## Set up

```bash
pip install transformers sentence-transformers torch scikit-learn numpy pandas
pip install anthropic openai google-genai ollama
```

Lesson 4.3, the last lab of lesson 4.4 and the project need one model provider. Choose one:

- **A cloud key** from [Claude](https://platform.claude.com), [OpenAI](https://platform.openai.com) or [Gemini](https://aistudio.google.com), which has a free tier.
- **A local model** with Ollama, which needs no key.

The lesson [Working with LLM APIs](03_llm_api/README.md) shows how to set up each of them. The **Run** button of the training site never passes a key on, so start these scripts in your own terminal.

The model names stand in [llm_client.py](llm_client.py). If a call says that a model does not exist, take a current name from the list of [Claude](https://platform.claude.com/docs/en/models/overview), [OpenAI](https://developers.openai.com/api/docs/models) or [Gemini](https://aistudio.google.com/docs/models).

## Where to go from here

- **Start:** [How LLMs Work](01_how_llms_work/README.md)
- **Next stage:** [Stage 5: AI Factories](../stage6_ai_factories/README.md), where such answers are made at scale
- **Previous stage:** [Stage 3: Neural Networks](../stage3_neural_networks/README.md)
