# Retrieval-Augmented Generation (RAG)

A language model does not know your runbooks, and it does not know last week's advisory. RAG finds the right passages in your own documents and puts them into the prompt. The model answers from them and names its source. In this lesson you build the whole path: cut, index, search, answer.

## The steps of this lesson

| Step | What you learn | Texts |
|:--|:--|:--|
| Vector Databases | How a store finds texts by meaning, and when you do not need one | [Lecture](0_vector_databases/lecture.md) |
| Document Chunking | How to cut a document so that every fact stays whole | [Lecture](1_chunking/lecture.md) · [Lab](1_chunking/handson.md) |
| Retrieval | How to test a search, and how to repair it | [Lecture](2_retrieval/lecture.md) · [Lab](2_retrieval/handson.md) |
| The Full RAG Pipeline | How chunks, rules and question become one prompt | [Lecture](3_rag_pipeline/lecture.md) · [Lab](3_rag_pipeline/handson.md) |

## The path of a question

1. **Index, once:** cut the documents into chunks, encode each chunk and store the vectors.
2. **Retrieve, for every question:** encode the question with the same model and find the nearest chunks.
3. **Augment:** write the rules, the chunks and the question into one prompt.
4. **Generate:** the model answers from the chunks and cites them.

## The labs

Each lab builds one Python script. Compare yours with the finished one at the end:

| Script | What it does | What it needs |
|:--|:--|:--|
| [solution_chunking.py](1_chunking/solution_chunking.py) | Cuts one text in three ways and counts the cost | Python only |
| [solution_retrieval.py](2_retrieval/solution_retrieval.py) | Searches 12 chunks and measures the ranks | The two packages below |
| [solution_rag_pipeline.py](3_rag_pipeline/solution_rag_pipeline.py) | Answers questions from the documents | The packages and a model provider |

Install the packages with `pip install sentence-transformers scikit-learn`. The first two scripts run on your computer without a key. The [overview of the lesson on LLM APIs](../03_llm_api/README.md) shows how to set up a provider for the third one. The **Run** button of the training site never passes a key on, so start the third script in your own terminal:

```bash
python curriculum/stage4_genai/04_rag/3_rag_pipeline/solution_rag_pipeline.py
```

## Where to go from here

- The stage project [security_assistant.py](../project/security_assistant.py) is a RAG assistant that you can extend. It adds a keyword search, because the embedding model alone mixes up CVE numbers.
- The [security documents](../data/README.md) of the project are good material for your own experiments.
- [Stage 5: AI Factories](../../stage6_ai_factories/README.md) shows where such answers are computed at scale.
