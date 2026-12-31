# ROC Curve and AUC

You draw the ROC curve of one model, compare three models on one plot, and fill in the full scorecard. Work from top to bottom in one file, `04_roc_and_auc.py`.

## Rebuild the data and the three models

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (roc_curve, roc_auc_score, accuracy_score,
                             precision_score, recall_score, f1_score)
```

The events are the same as in the lab The Baseline to Beat. If you have that file, copy its data part.

```python
np.random.seed(42)
n_benign, n_attack = 9_500, 500
# features: connection rate, bytes, number of ports
benign_data = np.column_stack([
    np.random.normal(10, 3, n_benign),
    np.random.normal(5000, 1500, n_benign),
    np.random.poisson(3, n_benign)
])
attack_data = np.column_stack([
    np.random.normal(18, 6, n_attack),
    np.random.normal(2800, 1200, n_attack),
    np.random.poisson(8, n_attack)
])
X = np.vstack([benign_data, attack_data])
y = np.array([0]*n_benign + [1]*n_attack)   # 0 = benign, 1 = attack
y[:10] = 1     # 10 benign events with the wrong label "attack"
y[-10:] = 0    # 10 attacks with the wrong label "benign"
idx = np.random.permutation(len(y))         # shuffle the rows
X, y = X[idx], y[idx]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

```python
scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
dummy = DummyClassifier(strategy='most_frequent').fit(X_train, y_train)
lr    = LogisticRegression(max_iter=1000, random_state=42).fit(X_tr_sc, y_train)
dt    = DecisionTreeClassifier(max_depth=5, random_state=42).fit(X_train, y_train)
```

The two trained models and the dummy are the same as in the lab Precision, Recall, F1.

## Draw the curve of one model

`roc_curve` tries every useful threshold and returns the two rates for each. Give it the probabilities. With finished 0 and 1 answers you would get a curve with a single corner and a wrong AUC.

```python
print("=" * 60)
print("TASK 1 — ROC curve for LogisticRegression")
print("=" * 60)
lr_scores = lr.predict_proba(X_te_sc)[:, 1]
fpr, tpr, thresholds = roc_curve(y_test, lr_scores)
auc_lr = roc_auc_score(y_test, lr_scores)
print(f"LogisticRegression AUC: {auc_lr:.3f}")     # 0.983

plt.figure(figsize=(7, 6))
plt.plot(fpr, tpr, label=f'LR (AUC={auc_lr:.3f})')
plt.plot([0,1], [0,1], 'k--', label='Random (AUC=0.50)')
idx_05 = np.argmin(np.abs(thresholds - 0.5))   # the point closest to 0.5
plt.scatter(fpr[idx_05], tpr[idx_05], color='red', zorder=5,
            label='threshold=0.5')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate (Recall)')
plt.title('ROC Curve — Intrusion Detector')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()
```

## Compare three models

The dummy gives every event the same score, so a row of zeros stands in for it.

```python
print("\n" + "=" * 60)
print("TASK 2 — ROC curves for three models")
print("=" * 60)
dummy_scores = np.zeros(len(y_test))   # always predicts benign
dt_scores = dt.predict_proba(X_test)[:, 1]
models_info = [
    ("DummyClassifier",    dummy_scores),
    ("LogisticRegression", lr_scores),
    ("DecisionTree",       dt_scores),
]
plt.figure(figsize=(8, 6))
for name, scores in models_info:
    fpr_m, tpr_m, _ = roc_curve(y_test, scores)
    auc_m = roc_auc_score(y_test, scores)
    plt.plot(fpr_m, tpr_m, label=f'{name} (AUC={auc_m:.3f})')
    print(f"{name:25s} AUC: {auc_m:.3f}")
plt.plot([0,1], [0,1], 'k--', label='Random')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC Curve Comparison')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()
```

```text
DummyClassifier           AUC: 0.500
LogisticRegression        AUC: 0.983
DecisionTree              AUC: 0.938
```

The dummy lies on the diagonal: it cannot rank anything. The curve of the tree consists of a few long straight lines. With a depth of 5 it has few leaves, and each leaf gives one score.

## Find the point closest to the corner

Perfect is the upper left corner. Measure the distance of every point to it and take the shortest.

```python
print("\n" + "=" * 60)
print("TASK 3 — Optimal threshold from ROC curve")
print("=" * 60)
distances = np.sqrt((1 - tpr)**2 + fpr**2)
best_idx  = np.argmin(distances)
print("Optimal threshold (min distance to top-left): "
      f"{thresholds[best_idx]:.3f}")
print(f"At this threshold: TPR={tpr[best_idx]:.3f}, FPR={fpr[best_idx]:.3f}")
```

```text
Optimal threshold (min distance to top-left): 0.086
At this threshold: TPR=0.940, FPR=0.033
```

"Optimal" is only the name of the rule. It catches 94 of 100 attacks, but 62 of its 156 alerts are false. The rule treats both rates as equally important and ignores that benign events are 19 times as common.

## Bonus: fill in the scorecard

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Full evaluation scorecard")
print("=" * 60)
all_models = [
    ("DummyClassifier",    dummy.predict(X_test), dummy_scores),
    ("LogisticRegression", lr.predict(X_te_sc),   lr_scores),
    ("DecisionTree",       dt.predict(X_test),    dt_scores),
]
print(f"{'Model':25s} {'Accuracy':>8} {'Precision':>9} "
      f"{'Recall':>7} {'F1':>7} {'AUC':>7}")
print("-" * 70)
for name, y_pred, scores in all_models:
    acc = accuracy_score(y_test, y_pred)
    p   = precision_score(y_test, y_pred, zero_division=0)
    r   = recall_score(y_test, y_pred)
    f   = f1_score(y_test, y_pred, zero_division=0)
    auc = roc_auc_score(y_test, scores)
    print(f"{name:25s} {acc:>8.3f} {p:>9.3f} {r:>7.3f} {f:>7.3f} {auc:>7.3f}")
```

```text
Model                     Accuracy Precision  Recall      F1     AUC
----------------------------------------------------------------------
DummyClassifier              0.950     0.000   0.000   0.000   0.500
LogisticRegression           0.986     0.928   0.770   0.842   0.983
DecisionTree                 0.984     0.878   0.790   0.832   0.938
```

Read it by column. Accuracy sees three similar models. The other four columns expose the dummy, and only AUC does so without depending on a threshold.

## Try it yourself

Zoom in on the left edge: add `plt.xlim(0, 0.02)` before the last `plt.show()`. Although its AUC is lower, the tree lies above the regression in places below a false positive rate of 1%. A SOC works in that region.
