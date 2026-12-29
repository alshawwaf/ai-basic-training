# Model Evaluation

When attacks are rare, accuracy misleads: a model that never raises an alert can still score 95%. This lesson builds the metrics that expose it (confusion matrix, precision, recall, F1, ROC AUC) and ends with choosing a threshold for a real SOC.

---

## Why Accuracy Is Misleading in Security

Imagine your network has 10,000 connections per hour. 100 are attacks (1%). If your model *always* predicts "benign", its accuracy is **99%** — but it catches zero attacks.

This is the **class imbalance problem**, and it's everywhere in security. You need better metrics.

---

## The Four Outcomes

Every prediction falls into one of four buckets:

|                    | Predicted: Attack                 | Predicted: Benign                   |
|:-------------------|:----------------------------------|:------------------------------------|
| **Actual: Attack** | True Positive (TP)                | False Negative (FN) — missed attack |
| **Actual: Benign** | False Positive (FP) — false alarm | True Negative (TN)                  |

---

## The Metrics

### Precision

> "Of all the alerts my model fires, how many are real attacks?"

```text
Precision = TP / (TP + FP)
```

Low precision = analyst fatigue from false alarms. High precision = every alert is worth investigating.

### Recall (Sensitivity)

> "Of all real attacks, how many did my model catch?"

```text
Recall = TP / (TP + FN)
```

Low recall = attacks slipping through. In security, this is often the more critical metric.

### F1 Score

> The harmonic mean of precision and recall — a single number that balances both.

```text
F1 = 2 × (Precision × Recall) / (Precision + Recall)
```

Use F1 when you need to balance catching attacks vs generating false alarms.

### ROC AUC

> Measures how well the model separates the two classes across *all* thresholds.

- AUC = 1.0: perfect separation
- AUC = 0.5: no better than random (coin flip)
- Rule of thumb: above 0.80 is good, above 0.90 is excellent

---

## The Precision-Recall Tradeoff

Lowering the decision threshold catches more attacks (higher recall) but generates more false alarms (lower precision):

| Threshold    | Precision | Recall | Behaviour                               |
|:-------------|:----------|:-------|:----------------------------------------|
| High (0.9)   | 0.984     | 0.600  | Catch fewer, but be almost certain      |
| Medium (0.5) | 0.928     | 0.770  | Balanced                                |
| Low (0.1)    | 0.617     | 0.920  | Catch most attacks, accept false alarms |

These are the numbers from exercise 5.

The right balance depends on your organisation:

- **SOC with large team:** can handle more false alarms → lower threshold, higher recall
- **Automated block rule:** must be high confidence → higher threshold, higher precision

---

## Confusion Matrix

A visual summary of all four outcomes. You want the diagonal (TP, TN) to be large and the off-diagonal (FP, FN) to be small.

---

## Key sklearn API

```python
from sklearn.metrics import (classification_report, confusion_matrix,
                              ConfusionMatrixDisplay, roc_auc_score,
                              RocCurveDisplay)

print(classification_report(y_test, y_pred))
print(f"ROC AUC: {roc_auc_score(y_test, y_proba):.4f}")
RocCurveDisplay.from_predictions(y_test, y_proba)  # draws the curve
```

---

## What to Notice When You Run It

1. The confusion matrix — where are the misclassifications?
2. Precision vs recall for the "Attack" class — which is higher? What does that mean?
3. The ROC curve — the further into the top-left corner, the better
4. The threshold sensitivity table — see how precision/recall shift

The lab data makes these questions real. Attacks and benign traffic overlap, and 20 of the 10,000 labels are wrong. LogisticRegression scores 0.986 accuracy, yet at the default threshold it misses 23 of the 100 attacks in the test set and raises 6 false alarms.

---

## Workshop: Model Evaluation on Imbalanced Security Data

In this workshop you will discover why accuracy is a dangerous metric for imbalanced security datasets, build a complete evaluation toolkit (confusion matrix, precision, recall, F1, ROC/AUC), and learn how to tune decision thresholds based on operational priorities. The dataset has a 5% attack rate — a realistic proportion for many security monitoring scenarios. All five labs use the same data.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **The Accuracy Trap** | DummyClassifier, 95% accuracy that catches 0 attacks | [Lecture](1_the_accuracy_trap/lecture.md) | [Lab](1_the_accuracy_trap/handson.md) | [Solution](1_the_accuracy_trap/solution_the_accuracy_trap.py) |
| 2 | **Confusion Matrix** | TP/TN/FP/FN for security, compute manually and with sklearn | [Lecture](2_confusion_matrix/lecture.md) | [Lab](2_confusion_matrix/handson.md) | [Solution](2_confusion_matrix/solution_confusion_matrix.py) |
| 3 | **Precision, Recall, and F1** | Precision, recall, F1, security tradeoffs | [Lecture](3_precision_recall_f1/lecture.md) | [Lab](3_precision_recall_f1/handson.md) | [Solution](3_precision_recall_f1/solution_precision_recall_f1.py) |
| 4 | **ROC Curve and AUC** | ROC curve, AUC, compare three models | [Lecture](4_roc_and_auc/lecture.md) | [Lab](4_roc_and_auc/handson.md) | [Solution](4_roc_and_auc/solution_roc_and_auc.py) |
| 5 | **Threshold Tuning for Your Use Case** | Threshold sensitivity, pick for use case | [Lecture](5_threshold_tuning/lecture.md) | [Lab](5_threshold_tuning/handson.md) | [Solution](5_threshold_tuning/solution_threshold_tuning.py) |

### Run a solution

Start the script in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage1_classic_ml/05_model_evaluation/1_the_accuracy_trap/solution_the_accuracy_trap.py
```

---

## Where next

- **Stage project:** [phishing_detector.py](../project/phishing_detector.py)
- **Next stage:** [Stage 2: Intermediate ML](../../stage2_intermediate/README.md)
- **Stage index:** [Stage 1: Classic ML](../README.md)
