# Sentence Embeddings

Two tickets arrive: "The server is not responding" and "The host is down". A keyword rule sees two different problems, because the important words do not match. An embedding model turns each sentence into one list of numbers, and the two lists turn out to be similar. This is how software groups texts by what they are about.

## One vector for the whole sentence

In the lesson How LLMs Work you compared single words with cosine similarity. The formula stays the same here. Two things are new: the vectors come from a real model with 384 numbers each, and one vector stands for a whole sentence.

How does a sentence become one vector? The model first gives every token a vector that takes in its neighbours, as you saw with attention. Then it averages these vectors and scales the result to length 1. The average is the **sentence embedding**.

| Sentence | First 3 of 384 numbers | Score with the first row |
|:--|:--|--:|
| The system was compromised via phishing | -0.051, 0.056, -0.008 | 1.00 |
| A spear-phishing email led to the breach | -0.079, 0.047, 0.063 | 0.66 |
| Pizza delivery takes 30 minutes | 0.010, 0.040, 0.014 | 0.05 |

The first numbers do not show which sentences belong together. No single number has a meaning of its own. The likeness appears when all 384 are compared at once:

```python
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")   # 91 MB, runs on a CPU
vectors = model.encode(["first sentence", "second sentence"])  # shape (2, 384)
scores = cosine_similarity(vectors)               # shape (2, 2)
```

## Why related sentences end up close together

`all-MiniLM-L6-v2` learned from about 1.17 billion pairs of texts that belong together, such as a question and its answer ([model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)). Training pulled the two halves of a pair together and pushed the other texts away. This is called **contrastive learning**.

So the model learned what appears together, not what is true or dangerous. The next picture compares five short security messages and one about a parcel. Look for two pairs that stand out a little from the rest.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_sentence_similarity.png" alt="A table of similarities between six sentences. The two PowerShell sentences score 0.31, the two login sentences 0.22. All other pairs lie between -0.09 and 0.18, also the pairs of two security sentences.">
  <div class="vis-caption">Six sentences, every pair compared with all-MiniLM-L6-v2. Only the two PowerShell sentences (0.31) and the two login sentences (0.22) stand out. There is no block of "attacks".</div>
</div>

## A high score means the same topic

These scores come from the same model. Read the last column from top to bottom:

| Kind of pair | Example | Score |
|:--|:--|--:|
| Unrelated | "The system was compromised via phishing" and "Pizza delivery takes 30 minutes" | 0.05 |
| Same meaning, other words | "The server is not responding" and "The host is down" | 0.44 |
| One normal, one attack | "Administrator created a new user account on DC-01" and "Attacker created a new user account on DC-01" | 0.79 |
| Opposite meaning | "The host is infected" and "The host is not infected" | 0.95 |

The pair with the opposite meaning wins, because the two sentences share almost every word. So no fixed number means "the same". Compare scores with each other, and use them to find texts about a topic.

## How to choose an embedding model

Models differ in quality, in language and in how much text they read. `all-MiniLM-L6-v2` reads only the first 256 word pieces and ignores the rest. Longer vectors can hold more detail, but they need more storage and more time to compare.

| Model | Numbers per vector | Where it runs |
|:--|--:|:--|
| `all-MiniLM-L6-v2` | 384 | on your own computer, free |
| OpenAI `text-embedding-3-small` | 1,536 | API |
| Cohere `embed-v5.0-pro` | 2,048 | API |
| OpenAI `text-embedding-3-large` | 3,072 | API |

The lengths are the defaults given by [OpenAI](https://developers.openai.com/api/docs/guides/embeddings) and [Cohere](https://docs.cohere.com/docs/cohere-embed) in December 2026.

> **Warning:** Compare only vectors from the same model. A MiniLM vector and an OpenAI vector have nothing to do with each other. If you change the model, you must encode every stored text again.

<!-- keeps the two boxes apart -->

> **Security angle:** Similarity is good for grouping: fifty tickets about the same outage land next to each other. It is a poor alarm, because the normal and the hostile account creation score 0.79. Also ask where the texts are encoded. With an API model, every ticket or log line leaves the network for the provider. A small local model keeps them inside.

<!-- keeps the two boxes apart -->

> **Takeaway:** A sentence embedding places a whole text by its topic. It finds texts that belong together, but it does not decide whether an event is good or bad.
