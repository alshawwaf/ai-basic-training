# Context Vectors

"Kill the process on the endpoint." "The storm may kill the crops." The embedding table holds only one row for "kill", so both sentences start with the same numbers. Attention changes that. It mixes each word with the words around it, and the result is its **context vector**.

## Attention mixes vectors by weight

You know the weights of "blocked" from the step Attention: 0.45 for "firewall", 0.28 for "malicious", and so on. Now each word hands over a vector, multiplied by its weight, and the results are added up.

This is the calculation for the first of the five numbers, with the values from the lab:

| Word | Weight | First number of its vector | Weight × number |
|:--|--:|--:|--:|
| the | 0.03 | 0.10 | 0.003 |
| firewall | 0.45 | 0.70 | 0.315 |
| blocked | 0.00 | 0.50 | 0.000 |
| malicious | 0.28 | 0.90 | 0.252 |
| connection | 0.24 | 0.65 | 0.156 |
| **Sum** | **1.00** | | **0.726** |

The other four numbers work the same way. In NumPy one line does all five, because `@` multiplies and adds in one go:

```python
context_blocked = attention[2] @ values   # [0.726  0.606 -0.334  0.461  0.231]
```

In a real model the result is then added to the word's own vector. So "blocked" keeps its meaning and gains the context: a firewall did it, and something malicious was stopped.

## Where the weights come from

In the lab the weights are given. A real model computes them. From each word's vector it makes three new ones, with the help of three tables that it learned in training:

| Vector | The question it answers | Example for "blocked" |
|:--|:--|:--|
| **Query** | What am I looking for? | Somebody who blocks, something that is blocked |
| **Key** | What do I offer? | "firewall" offers: I am a device that blocks |
| **Value** | What do I hand over? | The numbers that go into the mix |

The query of "blocked" is compared with the key of every word, which gives one score for each. A function called **softmax** then turns the scores into weights that add up to 1. You can check it with five example scores:

```python
import numpy as np

scores = np.array([0.00, 2.70, -3.00, 2.23, 2.08])
weights = np.exp(scores) / np.exp(scores).sum()
print(np.round(weights, 2))   # [0.03 0.45 0.   0.28 0.24]
```

The third weight is not exactly 0, but 0.0015. A softmax weight never reaches zero.

## The same word gets a different vector

You can measure the effect. We gave three sentences to `all-MiniLM-L6-v2` and took the vector of "kill" after its last layer. All three had started from the same row of the embedding table:

| Sentence A | Sentence B | Similarity of "kill" |
|:--|:--|--:|
| kill the process on the endpoint | kill the running service on the server | 0.93 |
| kill the process on the endpoint | the storm may kill the crops | 0.63 |
| kill the running service on the server | the storm may kill the crops | 0.60 |

The two commands stayed close together, and the storm moved away. A model repeats the mixing in every layer, so later layers mix vectors that already carry context.

> **Security angle:** A keyword rule sees "kill", "dump" or "execute" and fires, whether the text is a runbook, a weather report or an attacker's note. A model that works with context vectors can separate these cases. That makes it useful for sorting free text such as tickets, emails and reports. It costs far more computing time than a keyword rule, so use it after the rule, on the texts the rule has flagged.

<!-- keeps the two boxes apart -->

> **Takeaway:** A context vector is a weighted mix of the words around a word. It is the reason why an LLM can tell a command from a weather report, although both use the same word.
