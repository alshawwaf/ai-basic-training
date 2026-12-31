# How LLMs Work

A large language model predicts the next token, again and again. This lesson opens the parts that make this work: tokens, embeddings, attention and pretraining. Then it shows which type of model fits which job. You need no API key and no GPU.

## The steps of this lesson

| Step | What you learn | Texts |
|:--|:--|:--|
| Next-Token Prediction | The loop that writes every answer | [Lecture](0_next_token_prediction/lecture.md) |
| Tokenisation | How text becomes numbers | [Lecture](1_tokenisation/lecture.md) · [Lab](1_tokenisation/handson.md) |
| Vocabulary Limits | Unknown words, token cost and the context window | [Lecture](1_tokenisation/vocabulary_limits/lecture.md) · [Lab](1_tokenisation/vocabulary_limits/handson.md) |
| Embeddings | How a number gets a meaning | [Lecture](2_embeddings/lecture.md) · [Lab](2_embeddings/handson.md) |
| Comparing Embeddings | Cosine similarity, and what a score does not say | [Lecture](2_embeddings/comparing_embeddings/lecture.md) · [Lab](2_embeddings/comparing_embeddings/handson.md) |
| Attention | Which words matter to which | [Lecture](3_attention/lecture.md) · [Lab](3_attention/handson.md) |
| Context Vectors | How a word takes in its surroundings | [Lecture](3_attention/context_vectors/lecture.md) · [Lab](3_attention/context_vectors/handson.md) |
| Pretraining | Where the weights come from, and what they cost | [Lecture](4_pretraining/lecture.md) |
| Types of LLMs | Mixture of experts, five other names, four questions | [Lecture](6_types_of_llms/lecture.md) |
| LLMs vs Classic ML | Which tool for which job | [Lecture](5_llms_vs_classic_ml/lecture.md) |

## The labs

The six labs build three short Python scripts. Two labs that follow each other share one script, and each script stands on its own. Compare yours with the finished one at the end:

| Script | Built in the labs | What it does |
|:--|:--|:--|
| [solution_tokenisation.py](1_tokenisation/solution_tokenisation.py) | Tokenisation, Vocabulary Limits | Turns sentences into IDs and back, and shows what unknown words cost |
| [solution_embeddings.py](2_embeddings/solution_embeddings.py) | Embeddings, Comparing Embeddings | Looks up word vectors and ranks words by similarity |
| [solution_attention.py](3_attention/solution_attention.py) | Attention, Context Vectors | Reads attention weights and computes a context vector |

The first script is plain Python, and the other two need only NumPy. To run a finished script, start from the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage4_genai/01_how_llms_work/1_tokenisation/solution_tokenisation.py
```

The vocabulary, the vectors and the attention weights in the labs are small examples written by hand. They show the idea with numbers that you can check yourself. The lectures say so whenever a number comes from a real model.

## Before and after

You need the ideas of the lesson First Neural Network in Keras: weights, loss and training. The next lesson, [HuggingFace Pre-trained Models](../02_huggingface/README.md), runs real models on your own computer. All lessons of this stage are listed in the [overview of stage 4](../README.md).
