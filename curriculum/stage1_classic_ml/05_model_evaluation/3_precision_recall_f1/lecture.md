# Precision, Recall, and F1

> Back to [Lesson 1.5: Model Evaluation](../README.md)

---

## What You Will Learn

- The precise definitions of precision, recall, and F1
- The precision-recall tradeoff and why it matters in security
- When to prioritise precision vs recall for different security tools
- How to use `classification_report` effectively

---

## Concept: Precision vs Recall

> **Want to go deeper?** [Precision and recall — Wikipedia](https://en.wikipedia.org/wiki/Precision_and_recall)

**Precision** answers: "Of all the alerts my system raised, what fraction were real attacks?"

- High precision = low false alarm rate = analysts can trust alerts
- Low precision = alert fatigue = analysts start ignoring alerts

**Recall** answers: "Of all the real attacks that occurred, what fraction did my system catch?"

- High recall = few missed attacks
- Low recall = attackers slip through undetected

These two metrics pull in opposite directions:

- To increase recall: lower the decision threshold → more alerts → more true positives → but also more false alarms → lower precision
- To increase precision: raise the threshold → fewer, more confident alerts → fewer true positives → lower recall

**Precision and Recall -- which cells they use**

|                   | Predicted Benign | Predicted Attack |                                                                            |
|:------------------|:----------------:|:----------------:|:---------------------------------------------------------------------------|
| **Actual Benign** |        TN        |        FP        | Precision = TP / (TP + FP) -- "Of all alerts, how many were real attacks?" |
| **Actual Attack** |        FN        |        TP        | Recall = TP / (TP + FN) -- "Of all real attacks, how many did we catch?"   |

F1 = 2 * Precision * Recall / (Precision + Recall) -- balances both; punishes if either is low

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_pr_tradeoff.png" alt="Line plot of precision (violet), recall (red) and F1 (cyan dashed) against decision threshold from 0.05 to 0.95. Precision rises from 0.47 to 0.98 as the threshold increases. Recall falls from 0.95 to 0.56. F1 peaks at threshold 0.485 at about 0.85. A vertical orange line marks the max-F1 threshold and a grey dotted line marks the default 0.5">
  <div class="vis-caption">Real precision-recall tradeoff from the trained LogisticRegression. Pushing the threshold up trades recall for precision: the same model behaves differently at every threshold.</div>
</div>

---

## Concept: F1 Score

F1 is the harmonic mean of precision and recall:

```text
F1 = 2 × Precision × Recall / (Precision + Recall)
```

It gives a single number that balances both. The harmonic mean penalises imbalance: a model with P=0.99 and R=0.01 has F1 = 0.02, not 0.50. Both metrics must be reasonable for F1 to be high.

**Fbeta score** generalises this: `F_beta = (1 + β²) × P × R / (β²P + R)`

- β=1: equal weight (standard F1)
- β=2: recall weighted twice as heavily (good for catch-all security tools)
- β=0.5: precision weighted twice as heavily (good for high-fidelity alerting)

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_f1_f2_compare.png" alt="Grouped bar chart comparing F1 (cyan) and F2 (red) across three models. DummyClassifier scores 0.00 on both. LogisticRegression: F1=0.84, F2=0.80. DecisionTree: F1=0.83, F2=0.81">
  <div class="vis-caption">F1 vs F2 on the three lab models. F2 weighs recall higher, so it is lower than F1 for both trained models: recall is their weaker side. The ranking flips, because the tree catches two more attacks.</div>
</div>

---

## Concept: Security Use Case Guidelines

| Use case                               | Priority                             | Metric to optimise |
|:---------------------------------------|:-------------------------------------|:-------------------|
| Email phishing filter                  | Catch all phishing, FP is acceptable | High recall        |
| High-fidelity threat intelligence feed | Only flag confirmed threats          | High precision     |
| IDS (intrusion detection)              | Balance both                         | F1 or F2 score     |
| Incident response auto-escalation      | High confidence required             | High precision     |
| Malware sandbox submission             | Cast wide net                        | High recall        |

---

## Concept: Per-class vs Macro vs Weighted Average

`classification_report` shows several average types:

| Average      | How it's computed                 | When to use                            |
|:-------------|:----------------------------------|:---------------------------------------|
| Per-class    | Metrics for each individual class | Always check attack class specifically |
| Macro avg    | Unweighted mean across classes    | When both classes matter equally       |
| Weighted avg | Average weighted by class support | Overall summary. It hides a weak rare class: the dummy that catches no attack still gets a weighted F1 of 0.93 |

For security with class imbalance: **always read per-class metrics for the attack class**, not the macro average.

---

## What Each Task Asks You to Do

### Task 1: Compare Models on Precision and Recall

Train DummyClassifier, LogisticRegression, and DecisionTreeClassifier. Print a summary table with precision, recall, and F1 for the attack class only.

### Task 2: F1 Score Breakdown

For the LogisticRegression model, print the full `classification_report`. Identify which metric you would focus on if your goal is (a) to catch every attack, (b) to minimise false alarms.

### Task 3: The Tradeoff Illustrated

For LogisticRegression, compute precision and recall at nine thresholds from 0.1 to 0.9. Plot precision and recall as two lines on the same chart with threshold on the x-axis.

### Task 4 (BONUS) — F2 Score

Compute the F2 score (recall-weighted F1) for each model. Explain why F2 is often more appropriate than F1 for security applications.

---

## Expected Outputs

```text
TASK 1 — Model comparison: attack-class metrics
Model                     Precision  Recall      F1
-------------------------------------------------------
DummyClassifier               0.000   0.000   0.000
LogisticRegression            0.928   0.770   0.842
DecisionTree                  0.878   0.790   0.832

TASK 2 — Full classification report
              precision    recall  f1-score   support

      benign       0.99      1.00      0.99      1900
      attack       0.93      0.77      0.84       100

    accuracy                           0.99      2000
   macro avg       0.96      0.88      0.92      2000
weighted avg       0.98      0.99      0.98      2000

To catch every attack: optimise RECALL for attack class
To minimise false alarms: optimise PRECISION for attack class

TASK 3 — Precision and recall across thresholds
Precision-recall vs threshold plot created.

TASK 4 (BONUS) — F1 vs F2 score
Model                          F1      F2
------------------------------------------
DummyClassifier             0.000   0.000
LogisticRegression          0.842   0.797
DecisionTree                0.832   0.806
```

> **What the chart in Task 3 shows:** Two lines that cross. From threshold 0.1 to 0.9, precision climbs from 0.617 to 0.984 and recall falls from 0.920 to 0.600.

---

## Common Mistakes

| Mistake                                                     | Consequence                                              | Fix                                       |
|:------------------------------------------------------------|:---------------------------------------------------------|:------------------------------------------|
| Reading macro-average recall instead of attack-class recall | Hides poor attack detection                              | Always check per-class metrics            |
| Optimising F1 when recall is what matters                   | Some attacks still slip through                          | Use F2 score or explicit recall threshold |
| Reporting precision without recall                          | Misleading — high precision with low recall is still bad | Always report both                        |
| Using `average='macro'` in precision_score for attack class | Gets average over both classes                           | Leave `average` out (the default scores class 1) or read the report |

---

## Where next

- **Do the lab:** [Lab 3: Precision, Recall, and F1](handson.md)
- **Solution script:** [solution_precision_recall_f1.py](solution_precision_recall_f1.py)
- **Next exercise:** [ROC Curve and AUC](../4_roc_and_auc/lecture.md)
- **Lesson index:** [Lesson 1.5: Model Evaluation](../README.md)
