# Confusion Matrix

> Back to [Lesson 1.5: Model Evaluation](../README.md)

---

## What You Will Learn

- What TP, TN, FP, and FN mean in a security context
- How to compute a confusion matrix manually and with sklearn
- How to interpret and visualise a confusion matrix heatmap
- How to derive accuracy, precision, recall, and F1 directly from the matrix

---

## Concept: The Four Outcomes

> **Want to go deeper?** [Confusion matrix — Wikipedia](https://en.wikipedia.org/wiki/Confusion_matrix)

Every prediction for a binary security classifier falls into one of four cells:

|  | Predicted: Benign | Predicted: Attack |
|:--|:--|:--|
| **Actual: Benign** | TN (True Negative) | FP (False Positive) |
| **Actual: Attack** | FN (False Negative) | TP (True Positive) |

| Outcome | Security meaning | Cost |
|:--|:--|:--|
| **TP** (True Positive) | Attack correctly flagged | Low, this is what we want |
| **TN** (True Negative) | Benign traffic correctly passed | Low, no action needed |
| **FP** (False Positive) | Legitimate traffic falsely blocked | Medium, analyst time wasted |
| **FN** (False Negative) | Attack missed entirely | High, user/system compromised |

In security, FN cost >> FP cost. A missed attack is almost always more damaging than a false alarm.

---

## Concept: Deriving All Metrics from the Matrix

Once you have TP, TN, FP, FN, every metric follows:

**Confusion matrix with metric zones: the result of the lab**

|                   | Predicted **Benign** | Predicted **Attack** |
|:------------------|:---------------------|:---------------------|
| **Actual Benign** | TN = 1,894           | FP = 6               |
| **Actual Attack** | FN = 23              | TP = 77              |

- **Precision** uses the *Predicted Attack* column → `TP / (FP + TP)`
- **Recall** uses the *Actual Attack* row → `TP / (FN + TP)`
- **Accuracy** uses the diagonal → `(TN + TP) / total`

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_metric_zones.png" alt="Diagram of the 2x2 confusion matrix. Top-left TN=1,894 (cyan), top-right FP=6 (orange), bottom-left FN=23 (red), bottom-right TP=77 (green). A red dashed rectangle outlines the bottom row labelled Recall = TP/(TP+FN). A violet dashed rectangle outlines the right column labelled Precision = TP/(TP+FP)">
  <div class="vis-caption">Real lab numbers laid out as a confusion matrix. Each metric uses a different slice — recall reads the <em>actual attack</em> row, precision reads the <em>predicted attack</em> column.</div>
</div>

| Metric               | Formula                                       |
|:---------------------|:----------------------------------------------|
| Accuracy             | (TP + TN) / (TP + TN + FP + FN)               |
| Precision            | TP / (TP + FP)                                |
| Recall (Sensitivity) | TP / (TP + FN)                                |
| Specificity          | TN / (TN + FP)                                |
| F1                   | 2 × Precision × Recall / (Precision + Recall) |
| False Positive Rate  | FP / (FP + TN)                                |

**Example:** With TP=77, TN=1894, FP=6, FN=23:

- Accuracy = (77+1894) / 2000 = 0.986
- Precision = 77 / (77+6) = 0.928
- Recall = 77 / (77+23) = 0.770

---

## Concept: Visualising the Confusion Matrix

A heatmap makes the matrix easier to read at a glance. Color intensity indicates the magnitude of each cell. When both classes are about the same size, a good model gives a dark diagonal (TN, TP) and light errors (FP, FN).

With rare attacks only TN is dark. In the lab, TP = 77 is almost as pale as the errors, because the color scale runs up to TN = 1,894. That is no sign of a bad model: read the numbers. To compare the colors, give each row as a share of its own total with `confusion_matrix(y_test, y_pred, normalize='true')` and `fmt='.2f'`. The attack row then shows 0.23 missed and 0.77 caught.

Using seaborn:

```python
import seaborn as sns
cm = confusion_matrix(y_test, y_pred)
sns.heatmap(cm, annot=True, fmt='d',
            xticklabels=['Benign', 'Attack'],
            yticklabels=['Benign', 'Attack'],
            cmap='Blues')
```

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_confusion_heatmap.png" alt="Confusion matrix heatmap from the trained LogisticRegression. Top-left TN=1,894 is dark blue. The other three cells are almost white: top-right FP=6, bottom-left FN=23, bottom-right TP=77. Each cell is labelled with its security meaning">
  <div class="vis-caption">Real <code>confusion_matrix(y_test, y_pred)</code> rendered as a heatmap. Only TN is dark, because benign events are 95% of the data. The 77 caught attacks are as pale as the errors, so read the numbers, not the colors.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Compute Manually

From the test predictions, manually extract TP, TN, FP, FN using boolean masking (no sklearn). Print each value with a label and security interpretation.

### Task 2: Verify with sklearn

Use `confusion_matrix(y_test, y_pred)` to get the matrix. Verify it matches your manual calculation. Print the matrix with labelled rows/columns.

### Task 3: Derive Metrics from the Matrix

Using only TP, TN, FP, FN (not sklearn.metrics functions), compute accuracy, precision, recall, specificity, and F1. Print each with its formula as a comment.

### Task 4 (BONUS) — Confusion Matrix Heatmap

Create a seaborn heatmap of the confusion matrix. Annotate with both counts and percentages.

---

## Expected Outputs

```text
TASK 1 — Manual confusion matrix values
True Negatives  (TN) = 1894  — benign correctly ignored
False Positives (FP) =    6  — benign falsely flagged (alert fatigue)
False Negatives (FN) =   23  — ATTACKS MISSED! (most dangerous)
True Positives  (TP) =   77  — attacks correctly caught

Total: 2000 (should be 2000)

TASK 2 — sklearn confusion matrix
              Predicted Benign  Predicted Attack
Actual Benign        1894                 6
Actual Attack          23                77

Matches manual calculation: True ✓

TASK 3 — Metrics derived from confusion matrix
Accuracy    = (TP+TN)/(TP+TN+FP+FN) = 0.986
Precision   = TP/(TP+FP)             = 0.928
Recall      = TP/(TP+FN)             = 0.770
Specificity = TN/(TN+FP)             = 0.997
F1          = 2*P*R/(P+R)            = 0.842
```

> **Errors in both directions:** The model raises 6 false alarms and misses 23 attacks. Accuracy is 0.986 all the same, because 1,900 of the 2,000 events are benign. Only recall (0.770) shows the missed attacks.

---

## Common Mistakes

| Mistake                                   | Consequence                                        | Fix                                                                                                   |
|:------------------------------------------|:---------------------------------------------------|:------------------------------------------------------------------------------------------------------|
| sklearn confusion matrix row/column order | Row 0 = class 0 (benign), row 1 = class 1 (attack) | Print with explicit labels to confirm                                                                 |
| Confusing precision and recall            | Wrong metric optimised                             | Precision = of what we flagged, how many were real; Recall = of all real attacks, how many we flagged |
| Reading FP as missed attacks              | FP are false alarms; FN are missed attacks         | FN = actual attacks predicted as benign                                                               |
| Ignoring TN count                         | TN also matters for specificity                    | Report specificity (TN rate) for completeness                                                         |

---

## Where next

- **Do the lab:** [Lab 2: Confusion Matrix](handson.md)
- **Solution script:** [solution_confusion_matrix.py](solution_confusion_matrix.py)
- **Next exercise:** [Precision, Recall, and F1](../3_precision_recall_f1/lecture.md)
- **Lesson index:** [Lesson 1.5: Model Evaluation](../README.md)
