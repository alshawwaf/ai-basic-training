# How LLMs Work

A language model predicts the next token, again and again. This lesson opens the three parts that make that work: tokens, embeddings and attention. No API key is needed.

---

## Concept: The core idea

An LLM (Large Language Model) is, at its core, a very sophisticated **next-token predictor**:

```mermaid
flowchart LR
    A["Input: The attacker used a SQL injection to"] --> B["LLM"]
    B --> C["A likely next token: exfiltrate"]
    C --> D["Add it to the input"]
    D --> A
```

When you use it, that is all it does: one token after the other, until the answer is complete. The skill (reasoning, coding, summarisation) comes from training, in two steps:

1. **Pre-training.** The model learns to predict the next token on a very large amount of text. For the largest Llama 3 model that was [15.6 trillion tokens](https://arxiv.org/abs/2407.21783).
2. **Fine-tuning.** It then learns from example answers and [human feedback](https://arxiv.org/abs/2203.02155), so that it follows instructions instead of only continuing the text.

---

## Tokens

Text is split into **tokens** before being processed. A token is roughly:

- 1 word (common words like "the", "attack")
- Part of a word ("Cybersecurity" → "Cyber" + "security")
- One to three characters, for strings that are not words, such as IDs and IP addresses

These are real splits from the tokeniser of GPT-4o and GPT-5 (`o200k_base`):

```text
"Hello world"     → ["Hello", " world"]                             2 tokens
"Cybersecurity"   → ["Cyber", "security"]                           2 tokens
"ransomware"      → ["r", "ansom", "ware"]                          3 tokens
"CVE-2024-1234"   → ["C", "VE", "-", "202", "4", "-", "123", "4"]   8 tokens
"203.0.113.45"    → ["203", ".", "0", ".", "113", ".", "45"]        7 tokens
```

The exact split depends on the tokeniser of each model. The same five texts, counted with three tokenisers:

| Text            | GPT-4o (`o200k_base`) | GPT-4 (`cl100k_base`) | `all-MiniLM-L6-v2` (WordPiece) |
|:----------------|----------------------:|----------------------:|-------------------------------:|
| `Hello world`   |                     2 |                     2 |                              2 |
| `Cybersecurity` |                     2 |                     3 |                              4 |
| `ransomware`    |                     3 |                     3 |                              2 |
| `CVE-2024-1234` |                     8 |                     7 |                              8 |
| `203.0.113.45`  |                     7 |                     7 |                              7 |

In plain English, a token is [about 4 characters](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them), or three quarters of a word. CVE IDs, IP addresses and file hashes get only about 2 characters per token, so logs use more tokens than normal text of the same length.

**Why tokens matter for you:**

- API pricing is per-token
- Context windows are measured in tokens, and each model has its own limit (the [tokenisation lecture](1_tokenisation/lecture.md) compares some models)
- Long documents need chunking to fit in context

---

## Embeddings

Before tokens are processed by the model, each is converted to an **embedding**: a list of hundreds or thousands of numbers that captures the token's meaning. An embedding model does the same for a whole word or sentence. These are real values from `all-MiniLM-L6-v2`, the embedding model of Lesson 4.2:

```text
                                               cosine similarity to "malware"
"malware"      → [-0.11,  0.05, -0.03, ...]    1.00    384 numbers
"ransomware"   → [-0.14,  0.09, -0.03, ...]    0.71    related
"pizza"        → [-0.09,  0.07, -0.02, ...]    0.18    unrelated
```

You cannot see the meaning in the first three numbers. The **cosine similarity** compares all 384 of them and gives one score, where 1 means the same direction.

**Semantic similarity** = similar vectors. This is how the model knows "virus" and "malware" are related without being told (their score is 0.74):

![Eighteen words as coloured points on a flat map. Threat words, network words, function words and food words form four groups.](../../../portal/static/lecture_assets/gn_embedding_space.png)

*Eighteen words in a real embedding model, flattened to two dimensions: threat words, network words, function words and food words form groups.*

A database that stores many such vectors and finds the nearest ones is a **vector database**. Lesson 4.4 explains it in [Vector databases](../04_rag/0_vector_databases/lecture.md).

---

## The Transformer architecture

The breakthrough behind today's LLMs is the **attention mechanism**:

![A heatmap of five rows and five columns with the attention weights of the sentence. The row "blocked" is marked: the 0.03, firewall 0.45, blocked 0.00, malicious 0.28, connection 0.24.](../../../portal/static/lecture_assets/gn_attention_matrix.png)

*Each row shows how much one word attends to each word of the sentence (example weights).*

In the sentence "the firewall blocked malicious connection", the word "blocked" attends most to "firewall" (0.45, who blocked), then to "malicious" (0.28) and "connection" (0.24, what was blocked), and hardly at all to "the" (0.03).

The model learns which tokens to "pay attention to". This allows it to connect words that are far apart, which older recurrent networks (RNNs) struggled with. A model that writes text, such as GPT, only looks at the tokens before the one it predicts.

---

## Why LLMs are different from classifiers

| Classic ML (Stages 1–3)                             | LLMs (Stage 4)                                                   |
|:----------------------------------------------------|:-----------------------------------------------------------------|
| Train from scratch                                  | Pre-trained on trillions of tokens                               |
| Mostly needs labelled data                          | No labels needed for pre-training                                |
| Single specific task                                | General purpose                                                  |
| From a handful to a few hundred thousand parameters | Billions of parameters                                           |
| Inference: microseconds to milliseconds             | Inference: one model run per new token, so seconds per answer    |
| Runs on laptop                                      | Usually needs a GPU or an API. Only small models run on a laptop |

---

## What to notice when you run it

1. What happens to a word that is not in the vocabulary. In lab 1, "ransomware" and even "on" become `<UNK>`
2. How similar security terms are in embedding space (cosine similarity). In lab 2, threat words and network words form two groups
3. Which words "blocked" attends to in lab 3, and how the weights turn into one context vector

---

## Workshop

This workshop takes the mystery out of large language models, with no API key required. You manipulate tokens, vectors and attention weights directly in NumPy and Python to build a real feel for what happens inside a model.

Work through the exercises in order, because each one builds on the previous.

### Exercises

| # | Lecture                                   | Lab                              | Solution                                          | What you do                                                   |
|:--|:------------------------------------------|:---------------------------------|:--------------------------------------------------|:--------------------------------------------------------------|
| 1 | [Tokenisation](1_tokenisation/lecture.md) | [Lab](1_tokenisation/handson.md) | [Script](1_tokenisation/solution_tokenisation.py) | Turn text into tokens and token IDs, and handle unknown words |
| 2 | [Embeddings](2_embeddings/lecture.md)     | [Lab](2_embeddings/handson.md)   | [Script](2_embeddings/solution_embeddings.py)     | Turn tokens into vectors and measure how close they are       |
| 3 | [Attention](3_attention/lecture.md)       | [Lab](3_attention/handson.md)    | [Script](3_attention/solution_attention.py)       | Read attention weights and compute a context vector from them |

Four more lectures have no lab:

- [Next-token prediction](0_next_token_prediction/lecture.md): the loop that every LLM runs, step by step. Read it first.
- [Pretraining](4_pretraining/lecture.md): how the weights get made. Read it after exercise 3.
- [Types of LLMs](6_types_of_llms/lecture.md): mixture of experts, five other types, and how to choose. Read it after pretraining.
- [LLMs vs classic ML](5_llms_vs_classic_ml/lecture.md): when to use which. Read it last.

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Run an exercise

```bash
# from the main folder of the project, the one that holds "curriculum"
python curriculum/stage4_genai/01_how_llms_work/1_tokenisation/solution_tokenisation.py
```

### Tips

- No GPU or internet connection is needed. Exercise 1 is plain Python, and exercises 2 and 3 need only NumPy.
- The numbers you see are simplified toy examples, not real LLM weights.
- The goal is intuition, not production-grade code.

**Next lesson**

- [Lesson 4.2: HuggingFace](../02_huggingface/README.md), to use pre-trained transformer models without training anything
- Back to [Stage 4](../README.md)
