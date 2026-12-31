# HuggingFace Pre-trained Models

Somebody has already trained a model for most text jobs. In this lesson you load three such abilities on your own computer: sorting logs with labels that you invent, turning sentences into vectors, and searching by meaning. None of these models was trained on your logs, so you also learn how to check them. The last step asks whether you should load a model from a stranger at all.

## The steps of this lesson

| Step | What you learn | Texts | Finished script |
|:--|:--|:--|:--|
| Zero-Shot Classification | Sort text into your own labels, and see where that fails | [Lecture](1_zero_shot_classification/lecture.md) · [Lab](1_zero_shot_classification/handson.md) | [solution_zero_shot_classification.py](1_zero_shot_classification/solution_zero_shot_classification.py) |
| Sentence Embeddings | One vector for a whole sentence, and what a score means | [Lecture](2_sentence_embeddings/lecture.md) · [Lab](2_sentence_embeddings/handson.md) | [solution_sentence_embeddings.py](2_sentence_embeddings/solution_sentence_embeddings.py) |
| Semantic Search | A search engine over six security documents | [Lecture](3_semantic_search/lecture.md) · [Lab](3_semantic_search/handson.md) | [solution_semantic_search.py](3_semantic_search/solution_semantic_search.py) |
| Can You Trust This Model? | What to check before you load a file from a public hub | [Lecture](4_can_you_trust_this_model/lecture.md) · [Lab](4_can_you_trust_this_model/handson.md) | [solution_can_you_trust_this_model.py](4_can_you_trust_this_model/solution_can_you_trust_this_model.py) |

## Set up the labs

All labs run on a CPU. The first lab downloads a model of 1.63 GB. The next two share one of 91 MB, and the last lab downloads nothing. Later runs use the copy on your disk.

```bash
pip install transformers sentence-transformers torch
```

To run a finished script, start from the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage4_genai/02_huggingface
python 1_zero_shot_classification/solution_zero_shot_classification.py
```

## Other tasks a pipeline can do

The function `pipeline` of the library `transformers` loads a model for a task that you name. These tasks come up in security work:

| Task | Name in the code | Example |
|:--|:--|:--|
| Text classification | `text-classification` | Sort emails, with a model trained for that job |
| Named entity recognition | `ner` | Find people, organisations and places in a report |
| Zero-shot classification | `zero-shot-classification` | Sort text into labels of your own |
| Summary, questions | `text-generation` with a chat model | Summarise a threat report |

Older tutorials use the names `summarization` and `question-answering`. Version 5 of `transformers` removed both ([migration guide](https://github.com/huggingface/transformers/blob/main/MIGRATION_GUIDE_V5.md#pipelines)).

Named entity recognition has a limit worth knowing. In "The Lazarus Group used 192.168.1.1 and CVE-2021-44228 in the attack", the default model finds the group, but not the IP address and not the CVE number. It learned only people, places, organisations and other names. IP addresses and CVE numbers have a fixed pattern, so a regular expression finds them without any model.

## Before and after

You need the ideas of the lesson [How LLMs Work](../01_how_llms_work/README.md), above all embeddings and cosine similarity. The next lesson, [Working with LLM APIs](../03_llm_api/README.md), moves to models that you direct in plain language. All lessons of this stage are listed in the [overview of stage 4](../README.md).
