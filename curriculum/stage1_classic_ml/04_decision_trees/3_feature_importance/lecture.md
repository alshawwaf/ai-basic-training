# Feature Importance

> Back to [Lesson 1.4: Decision Trees](../README.md)

---

## What You Will Learn

- How `feature_importances_` is calculated
- Why `connection_rate`, `unique_dest_ports` and `bytes_sent` dominate for network classification
- How to create a feature importance bar chart
- How to use importance scores to guide feature selection

---

## Concept: What feature_importances_ Measures

> **Want to go deeper?** [Decision tree learning — Wikipedia](https://en.wikipedia.org/wiki/Decision_tree_learning)

After training, `model.feature_importances_` is an array with one value per feature. Each value represents the total **information gain** contributed by that feature across all splits in the tree, normalised so all values sum to 1.0.

```python
feature_importances_ = [0.37, 0.31, 0.25, 0.06, 0.00, 0.00]  # sorted, rounded

# ^ ^
# most important least important
```

**Feature importance — which features drive predictions**

| Feature              | Importance | Share of total                                     |
|:---------------------|:-----------|:---------------------------------------------------|
| `connection_rate`    | **0.373**  | strongest: it is the root split and isolates DoS   |
| `unique_dest_ports`  | 0.314      | strong: separates port scans                       |
| `bytes_sent`         | 0.251      | strong: separates exfil from benign                |
| `duration_seconds`   | 0.062      | minor                                              |
| `bytes_received`     | 0.000      | not used by this tree                              |
| `failed_connections` | 0.000      | not used by this tree                              |
| **Sum**              | **1.000**  | importances are normalised                         |

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_feature_importance.png" alt="Horizontal bar chart of decision tree feature_importances_. Three red bars at the top: connection_rate 0.373, unique_dest_ports 0.314, bytes_sent 0.251. Below them a short cyan bar for duration_seconds 0.062, and 0.000 for failed_connections and bytes_received">
  <div class="vis-caption">Real <code>model.feature_importances_</code> from the trained lab tree. Three features account for 94% of the tree's gain; two are never used.</div>
</div>

This is also called the **Mean Decrease in Impurity (MDI)**. A feature that appears near the root (where it improves the split most) accumulates more importance.

**What it does NOT tell you:**

- Whether the relationship is positive or negative
- Whether a feature's effect is linear or non-linear
- Whether the feature would be important in a different model

---

## Concept: Why These Features Matter for Network Security

| Feature              | Importance in the lab | Reason                                                                                     |
|:---------------------|:----------------------|:-------------------------------------------------------------------------------------------|
| `connection_rate`    | High                  | DoS has an extreme rate; benign, scans and exfil are much lower                            |
| `unique_dest_ports`  | High                  | Port scanning contacts many ports; the other three classes use few                         |
| `bytes_sent`         | High                  | Exfiltration sends nearly three times as much as benign traffic                             |
| `duration_seconds`   | Low                   | Exfil lasts longest and DoS is brief, but rate and bytes already show most of that         |
| `failed_connections` | Zero                  | Port scans produce more failures, but `unique_dest_ports` separates scans better           |
| `bytes_received`     | Zero                  | Benign traffic receives more, but the ranges overlap too much to win a split at this depth |

The last two rows carry a lesson. A feature can differ between classes and still score zero, because a stronger feature already did its job. Importance describes this tree, not the feature alone.

---

## Concept: Using Importance for Feature Selection

If you are building a production sensor that needs to run on limited hardware, you might keep only the top-3 features and retrain:

```python
top3 = imp_df.nlargest(3, 'importance')['feature'].tolist()
X_train_small = X_train[top3]
X_test_small = X_test[top3]
model_small = DecisionTreeClassifier(max_depth=4).fit(X_train_small, y_train)
```

If the accuracy drop is small (< 2%), the simpler model is often preferred in production.

**Feature selection — keep top-3, retrain**

| Model | Features kept                                        | Accuracy  | Notes             |
|:------|:-----------------------------------------------------|:----------|:------------------|
| Full  | all 6                                                | **85.8%** | baseline          |
| Top-3 | `connection_rate`, `unique_dest_ports`, `bytes_sent` | 85.3%     | only 0.5 pp lower |

For a production sensor running on limited hardware, the simpler model is a good trade: it loses half a percentage point of accuracy and halves the feature pipeline.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_top3_comparison.png" alt="Two-bar comparison of test accuracy. Cyan bar for the full model with 6 features at 0.858 and red bar for the top-3 model (connection_rate, unique_dest_ports, bytes_sent) at 0.853">
  <div class="vis-caption">Same train/test split, two models. Dropping the three least important features costs 0.5 percentage points of test accuracy.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Print Feature Importances

Extract `model.feature_importances_` and create a DataFrame of (feature, importance) pairs, sorted descending. Print it. Verify that importances sum to 1.0.

### Task 2: Plot the Importance Bar Chart

Create a horizontal bar chart of feature importances (most important at top). Add value labels on each bar.

### Task 3: Retrain with Top-3 Features Only

Keep only the 3 most important features. Retrain the tree. Compare accuracy to the full-feature model. Is the accuracy drop acceptable?

### Task 4 (BONUS) — Importance vs Security Knowledge

Look at the importances and the feature descriptions. Write a comment for each feature explaining whether the importance ranking makes intuitive sense from a network security standpoint.

---

## Expected Outputs

```text
TASK 1 — Feature importances (sorted)
           feature  importance
   connection_rate    0.372692
 unique_dest_ports    0.314235
        bytes_sent    0.250803
  duration_seconds    0.062270
    bytes_received    0.000000
failed_connections    0.000000

Sum of importances: 1.000 ✓

TASK 2 — Feature importance bar chart
Bar chart created.

TASK 3 — Top-3 feature model vs full model
Top-3 features: ['connection_rate', 'unique_dest_ports', 'bytes_sent']
Full model accuracy:  0.858
Top-3 model accuracy: 0.853
Accuracy drop:        0.005
```

---

## Common Mistakes

| Mistake                               | Consequence                                       | Fix                                                                |
|:--------------------------------------|:--------------------------------------------------|:-------------------------------------------------------------------|
| Confusing importance with correlation | High importance ≠ linear correlation              | They measure different things                                      |
| Fitting on test data when retraining  | Data leakage                                      | Always fit on X_train only                                         |
| Assuming importance = causation       | Can lead to misleading conclusions                | Feature importance shows what the model uses, not real-world cause |
| Ignoring features with low importance | Some low-importance features interact with others | Check accuracy with/without them before discarding                 |

---

## Where next

- **Do the lab:** [Lab 3: Feature Importance](handson.md)
- **Solution script:** [solution_feature_importance.py](solution_feature_importance.py)
- **Next exercise:** [Depth and Overfitting](../4_depth_and_overfitting/lecture.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
