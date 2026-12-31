# Working with LLM APIs

You direct a general language model from your own code. In five steps you make a first call, give the model a role, get answers that a program can read, keep a conversation going, and choose the model that fits. The same code works with Claude, OpenAI, Gemini or a local model with Ollama.

## The steps of this lesson

| Step | What you learn | Texts |
|:--|:--|:--|
| Your First API Call | What goes out, what comes back, what it costs | [Lecture](1_first_api_call/lecture.md) · [Lab](1_first_api_call/handson.md) · [Script](1_first_api_call/solution_first_api_call.py) |
| System Prompt Design | How a few lines of text turn a general model into an analyst | [Lecture](2_system_prompts/lecture.md) · [Lab](2_system_prompts/handson.md) · [Script](2_system_prompts/solution_system_prompts.py) |
| Structured JSON Output | How to get records, and how to check them | [Lecture](3_structured_output/lecture.md) · [Lab](3_structured_output/handson.md) · [Script](3_structured_output/solution_structured_output.py) |
| Multi-Turn Conversation | Where the memory of a chat really lives | [Lecture](4_conversation/lecture.md) · [Lab](4_conversation/handson.md) · [Script](4_conversation/solution_conversation.py) |
| Choosing a Model | What temperature and thinking do, what a model costs, hosted or your own | [Lecture](5_choosing_a_model/lecture.md) · [Lab](5_choosing_a_model/handson.md) · [Script](5_choosing_a_model/solution_choosing_a_model.py) |

## Set up one provider

Install the library of the provider you use:

```bash
pip install anthropic            # Claude
pip install openai               # OpenAI
pip install google-genai         # Gemini
pip install ollama               # Ollama (local)
```

Then set one of these in the terminal in which you start the scripts. The lines are for PowerShell:

```powershell
$env:ANTHROPIC_API_KEY = "your-key-here"                    # Claude
$env:OPENAI_API_KEY = "your-key-here"                       # OpenAI
$env:GOOGLE_API_KEY = "your-key-here"                       # Gemini
$env:OLLAMA_MODEL = "huihui_ai/qwen3.5-abliterated:2B"      # Ollama
```

In the Command Prompt write `set NAME=value`, on macOS and Linux `export NAME=value`. The `set` form does nothing in PowerShell and shows no error there.

The helper [llm_client.py](../llm_client.py) finds the provider by itself. It checks Claude first, then OpenAI, Gemini and Ollama, and prints its choice in a `Provider:` line. The Run button of the training site never passes a key on, so use your own terminal:

```bash
python curriculum/stage4_genai/03_llm_api/1_first_api_call/solution_first_api_call.py
```

## Work without the cloud

With [Ollama](https://ollama.com) the model runs on your own computer. Your data stays there, and after a download of 1.9 GB you need neither a connection nor a key:

```bash
ollama pull huihui_ai/qwen3.5-abliterated:2B
```

"Abliterated" means that somebody has reduced the safety filtering of the model, so it declines fewer security questions. [Its page](https://ollama.com/huihui_ai/qwen3.5-abliterated) recommends it for research and testing, not for production. A small local model also makes more mistakes than the cloud models.

> **Warning:** The helper prefers a cloud key when it finds one. Read the `Provider:` line before you send anything sensitive. Google uses what you send on its free tier to improve its products, so keep real logs out of it.

## What it costs

The first four labs together cost less than 20 cents, even with the most expensive of the three cloud models. The lab Choosing a Model needs no key and costs nothing. The lecture Your First API Call has the prices and an example.

## Before and after

You should know what a token is, from the lesson [How LLMs Work](../01_how_llms_work/README.md). The next lesson, [RAG](../04_rag/README.md), lets the model answer from your own documents. All lessons of this stage are in the [overview of stage 4](../README.md).
