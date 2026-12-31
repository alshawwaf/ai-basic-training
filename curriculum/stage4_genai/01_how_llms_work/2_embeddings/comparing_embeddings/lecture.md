# Comparing Embeddings

An analyst searches the threat reports for "credential theft". The best report only says "password dumping", so a keyword search finds nothing. If both phrases are vectors, you can compare the vectors instead of the letters. The usual measure is **cosine similarity**.

## One score for the angle between two vectors

Picture each vector as an arrow that starts at zero. Two arrows that point the same way get the score 1. Two arrows at a right angle get 0, and two that point in opposite directions get -1. The length of the arrows does not matter, only the direction.

In code it is one division. The top multiplies the two rows number by number and adds up the results. The bottom removes the effect of the length:

```python
def cosine_sim(a, b):
    # the tiny 1e-8 avoids a division by zero for a row of zeros
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8)
```

For "malicious" and "suspicious" from the toy table the score is 0.99. For "malicious" and "benign" it is -0.91.

## The toy words fall into groups

If you compare all words with each other, the groups become visible. A high score stands inside a group, a low one between two groups:

| Group | Words | Inside the group | Against the threat words |
|:--|:--|:--|:--|
| Threat | malicious, suspicious, attack | 0.97 to 0.99 | the same group |
| Network | network, connection, port, firewall, traffic | 0.83 to 1.00 | 0.25 to 0.58 |
| Harmless | benign, normal | 0.98 | -0.91 to -0.72 |

These values are extreme on purpose. The table was written by hand, so that you can see the effect with four numbers.

## Real scores lie closer together

The next picture shows scores from a real model, `all-MiniLM-L6-v2`. Look at two things: how far the best pair stays below 1, and where the opposites "malicious" and "benign" land.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_cosine_pairs.png" alt="A bar chart of nine measured similarities. Virus and malware 0.74, malware and ransomware 0.71, malware and malicious 0.70, detected and identified 0.56, malicious and suspicious 0.55, the opposites malicious and benign 0.40, malicious and the 0.32, detected and pizza 0.21, malware and pizza 0.18.">
  <div class="vis-caption">Nine word pairs, measured with all-MiniLM-L6-v2. Related words score highest, but none comes close to 1, and the two opposites score 0.40.</div>
</div>

In a test for this lesson, twelve related pairs scored between 0.32 and 0.79, and twelve unrelated pairs between 0.13 and 0.32. So compare scores with each other. A fixed limit such as 0.95 would throw away every good match.

## Similar does not mean the same

Opposites appear in the same kind of sentences, so a real model places them near each other. With whole sentences the effect is stronger. These scores come from the same model:

| Text A | Text B | Score |
|:--|:--|--:|
| the attack was blocked | the attack was not blocked | 0.97 |
| the login was allowed | the login was blocked | 0.81 |
| credential theft | password dumping | 0.45 |
| credential theft | quarterly budget report | 0.04 |

The first two rows report opposite events and get the highest scores. Cosine similarity tells you that two texts are about the same topic. It does not tell you that they say the same thing.

> **Security angle:** This makes similarity a good search tool and a poor judge. For "credential theft" it ranks "password dumping" far above a budget report, although the two share no word. But never block or allow anything on this score alone, because "blocked" and "not blocked" look almost identical to it. Use it to find ten candidates, then let a rule, a classifier or a person decide.

<!-- keeps the two boxes apart -->

> **Takeaway:** Cosine similarity measures whether two texts are about the same thing. Compare the scores with each other, and do not read agreement into a high number.
