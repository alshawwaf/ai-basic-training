# From Regression to Classification

A mail gateway asks one question about every link: is this phishing? The answer has to be yes or no, and a straight line cannot give it. Logistic regression takes the same line, bends its output into a probability, and leaves the final decision to a rule you control.

## Why a straight line fails

Linear regression predicts a number without limits. That works for a response time. It breaks down when the only possible answers are 0 (legitimate) and 1 (phishing). In the lab you fit a line to 100 URL lengths, and it answers with numbers that make no sense.

| URL length | Answer of the line | Can it be a probability? |
|---:|---:|:--|
| 5 | -0.33 | No, below 0 |
| 80 | 0.73 | Yes |
| 500 | 6.67 | No, far above 1 |

The picture shows the same line across the lengths of the lab. It leaves the range from 0 to 1 at both ends. A line is also easy to tilt: add one phishing URL of 2,000 characters to the data, and the answer for 80 characters drops from 0.73 to 0.50.

<div class="lecture-visual"><img src="/static/lecture_assets/logreg_linear_fails.png" alt="Fifty legitimate URLs at 0 and fifty phishing URLs at 1, placed by length. A straight line through them falls below 0 on the left and climbs above 1 on the right."><div class="vis-caption">The 100 URL lengths of the lab with a fitted line. Below 28 characters it predicts less than 0, above 99 characters more than 1.</div></div>

## What the sigmoid does

Logistic regression still starts with a line. It multiplies each feature by a weight and adds everything up. The result is a score called z, and it can be any number. Then the **sigmoid** turns the score into a value between 0 and 1:

```python
def sigmoid(z):
    return 1 / (1 + np.exp(-z))
```

A score of 0 becomes 0.5. A score of 2 becomes 0.88, a score of 5 becomes 0.993. Negative scores mirror this: -2 becomes 0.12. The curve comes ever closer to 0 and 1 but never reaches them, so the model is never completely certain.

<div class="lecture-visual"><img src="/static/lecture_assets/logreg_sigmoid.png" alt="The S-shaped sigmoid curve for scores from -8 to 8, with marks at the scores -5, -2, 0, 2 and 5."><div class="vis-caption">The sigmoid for scores from -8 to 8. It is steep in the middle and flat at both ends, so new evidence counts most when the model is undecided.</div></div>

## One URL, from length to label

The lab trains a model with a single feature, the length of the URL. Training finds a weight of 0.1076 and a start value of -6.677. Here is what happens to a URL of 80 characters:

| Stage | Calculation | Result |
|:--|:--|:--|
| Feature | count the characters | 80 |
| Score | 0.1076 × 80 - 6.677 | z = 1.93 |
| Sigmoid | 1 / (1 + e^-1.93) | 0.87 |
| Label | is 0.87 at least 0.5? | phishing |

Only the third stage is new; the first two are plain linear regression. The boundary lies where the score is exactly 0. In this model that is a length of 62 characters. A URL of 62 characters is a coin toss for the model, and every character more or less tips the balance.

How does training find the two numbers? It tries weights and compares the probabilities with the true labels. A confident mistake costs a lot, a hesitant one little. The weights with the lowest total cost win. This cost is called **log-loss**, and you will meet it again with neural networks.

## Where the name misleads

Logistic regression is a classifier, in spite of its name. It is called regression because the first half of the calculation is one. It also has a limit: the score is a weighted sum, so the model can only learn that more of a feature means more or less risk. "Suspicious if very short or very long" is beyond it. The lesson Decision Trees shows a model that can learn such rules.

> **Security angle:** Length alone is weak evidence: the best cut sorts only 80% of 1,000 generated URLs correctly. But a probability is useful from day one: a gateway can block at 0.9, send 0.6 to a sandbox and let 0.1 pass. A plain yes or no gives you a single action.

<!-- keeps the two boxes apart -->

> **Takeaway:** Logistic regression turns evidence into a probability between 0 and 1. Where "suspicious" becomes "blocked" is your decision, not the model's.
