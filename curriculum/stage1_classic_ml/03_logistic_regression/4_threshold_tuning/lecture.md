# Threshold Tuning

> Back to [Lesson 1.3: Logistic Regression](../README.md)

---

## What You Will Learn

- How to retrieve probability scores with `predict_proba()`
- Why the default 0.5 threshold is not always optimal for security
- How changing the threshold affects precision and recall
- How to choose a threshold based on operational priorities

---

## Concept: predict_proba() vs predict()

> **Want to go deeper?** [Precision and recall — Wikipedia](https://en.wikipedia.org/wiki/Precision_and_recall)

`model.predict(X)` returns hard labels (0 or 1) using the default 0.5 threshold.

`model.predict_proba(X)` returns a 2-column array: `[:, 0]` is P(legitimate), `[:, 1]` is P(phishing). You can then apply any threshold yourself:

```python
probs = model.predict_proba(X_test_scaled)[:, 1]  # P(phishing) for each URL
threshold = 0.3
y_pred_custom = (probs >= threshold).astype(int)
```

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_proba_hist.png" alt="Histogram of predict_proba output split by true class. Cyan bars (actual legitimate) are highest near 0; red bars (actual phishing) are highest near 1; both spread toward the middle and a black dashed line at 0.5 marks the default threshold">
  <div class="vis-caption">Real <code>model.predict_proba(X_test_scaled)[:, 1]</code> on the held-out test set, coloured by the true label. Most points sit near the two ends. The ones in the middle are the close calls the threshold actually decides.</div>
</div>

---

## Concept: The Precision-Recall Tradeoff

When you lower the threshold:

- More URLs are flagged as phishing
- You catch more real phishing (higher recall)
- But you also flag more legitimate URLs (lower precision)

When you raise the threshold:

- Fewer URLs are flagged
- You only flag URLs you are very confident about (higher precision)
- But you miss more actual phishing (lower recall)

This is a **fundamental tradeoff** — you cannot have both perfect precision and perfect recall simultaneously (unless your model is perfect).

**The precision-recall tradeoff as you slide the threshold**

|  | Low threshold (0.2) | High threshold (0.7) |
|:--|:--|:--|
| **Rule applied** | flag as phishing if `P ≥ 0.2` | flag as phishing if `P ≥ 0.7` |
| **Recall** | **HIGH** (catches almost all phishing) | LOWER (misses some) |
| **Precision** | LOWER (more false alarms) | **HIGH** (few false alarms) |
| **Alerts produced** | many | few |
| **Dominant error type** | False Positives (analyst fatigue) | False Negatives (missed attacks) |

Sliding the threshold trades the two error types against each other. There is no single "best" setting — only the one that matches your operational priorities.

| Priority | Preferred threshold | Effect |
|:--|:--|:--|
| **Catch every phishing URL (security-first)** | Low (0.2–0.3) | High recall, lower precision |
| **Minimise analyst alert fatigue** | High (0.6–0.7) | High precision, lower recall |
| **Balance both** | Medium (0.4–0.5) | Moderate recall and precision |

---

## Concept: The Tradeoff Table

A useful operational tool is a table that shows how metrics change across thresholds:

| Threshold | Precision | Recall |   F1 | Flagged |
|----------:|----------:|-------:|-----:|--------:|
|       0.2 |      0.78 |   0.98 | 0.87 |     126 |
|       0.3 |      0.83 |   0.92 | 0.87 |     111 |
|       0.5 |      0.88 |   0.91 | 0.90 |     103 |
|       0.7 |      0.95 |   0.87 | 0.91 |      92 |

These are the numbers from the lab: 200 test URLs, 100 of them phishing. F1 barely moves between 0.2 and 0.7, so it cannot make the choice for you. The costs of the two error types have to.

You present this to stakeholders and they decide what to optimise for.

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_threshold_sweep.png" alt="Line plot of precision (cyan), recall (red), and F1 (violet) against threshold from 0.05 to 0.95, with a vertical dashed line at 0.5 marking the default. As threshold rises, precision climbs and recall falls">
  <div class="vis-caption">Real precision/recall/F1 swept across 19 threshold settings on the lab model. Slide the threshold left to chase recall, right to chase precision.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_pr_curve.png" alt="Precision-recall curve from sklearn precision_recall_curve drawn in cyan with the area shaded; a red dot annotated 'threshold = 0.5' marks the default operating point in the upper-right corner">
  <div class="vis-caption">Real <code>precision_recall_curve(y_test, probs)</code>. Each point on the curve is one threshold setting — picking a threshold means picking a point on this curve.</div>
</div>

---

## Concept: Cost Asymmetry in Security

In phishing detection, the two types of errors have very different costs:

| Error                  | Name           | Consequence                               |
|:-----------------------|:---------------|:------------------------------------------|
| Miss a phishing URL    | False Negative | User visits the site, credentials stolen  |
| Block a legitimate URL | False Positive | User gets a warning; slight inconvenience |

The cost of a False Negative is typically **much higher** than a False Positive. This asymmetry justifies using a **lower threshold** than 0.5, accepting more false alarms to catch more real attacks.

---

## What Each Task Asks You to Do

### Task 1: Get Probability Scores

Call `predict_proba()` and inspect the output. Print the probability scores and default labels for the first 10 test samples. Note which ones are "close calls" (probability near 0.5).

### Task 2: Apply Custom Thresholds

Test thresholds 0.2, 0.3, 0.5, 0.7 and 0.8. For each, print precision, recall, F1, and the number of URLs flagged. Build a comparison table.

### Task 3: Choose a Threshold for Your Use Case

You are a security analyst. Your manager says: "We must catch at least 95% of phishing attempts; alert fatigue is a secondary concern." Find the highest threshold that still achieves recall >= 0.95 and print it. (Lower ones also reach the target, but with more false alarms.)

### Task 4 (BONUS) — Plot the Precision-Recall Curve

Use sklearn's `precision_recall_curve()` to plot how precision and recall change across all possible thresholds. Mark the 0.5 threshold point on the curve.

---

## Expected Outputs

```text
TASK 1 — Probability scores vs hard labels
 P(phishing)  predicted_label  actual
    0.956627                1       1
    0.149721                0       0
    0.154532                0       0
    0.080529                0       0
    0.999860                1       1
    0.994380                1       1
    0.951161                1       1
    0.893893                1       1
    0.012315                0       0
    0.034123                0       0

Close calls (P between 0.4 and 0.6): 9

TASK 2 — Threshold comparison table
 Threshold | Precision |  Recall |     F1 |  Flagged
-------------------------------------------------------
      0.20 |     0.778 |   0.980 |  0.867 |      126
      0.30 |     0.829 |   0.920 |  0.872 |      111
      0.50 |     0.883 |   0.910 |  0.897 |      103
      0.70 |     0.946 |   0.870 |  0.906 |       92
      0.80 |     0.977 |   0.840 |  0.903 |       86

TASK 3 — Find threshold for recall >= 0.95
Highest threshold for recall>=0.95: 0.24
  Actual recall:    0.960
  Precision:        0.800
  URLs flagged:     120 / 200
```

---

## Common Mistakes

| Mistake                                     | Consequence                         | Fix                                                  |
|:--------------------------------------------|:------------------------------------|:-----------------------------------------------------|
| Using `predict_proba(X)[:, 0]`              | Gets P(legitimate), not P(phishing) | Use `[:, 1]` for the positive class                  |
| Forgetting to re-scale X_test               | Wrong probabilities                 | Always pass `X_test_scaled` to the scaled model      |
| Maximising accuracy when choosing threshold | Accuracy ignores cost asymmetry     | Optimise for recall or F1 depending on business need |
| Choosing threshold on test data             | Data leakage                        | Ideally choose threshold on a validation set         |

---

## Where next

- **Do the lab:** [Lab 4: Threshold Tuning](handson.md)
- **Solution script:** [solution_threshold_tuning.py](solution_threshold_tuning.py)
- **Next lesson:** [Lesson 1.4: Decision Trees](../../04_decision_trees/README.md)
- **Lesson index:** [Lesson 1.3: Logistic Regression](../README.md)
