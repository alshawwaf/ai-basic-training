# Precision, Recall, F1

You compare three models on the attack class, watch precision and recall pull apart, and see F1 and F2 pick different winners. Work from top to bottom in one file, `03_precision_recall_f1.py`.

## Rebuild the data and train three models

```python
import numpy as np
import matplotlib.pyplot as plt
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (precision_score, recall_score, f1_score,
                             classification_report, fbeta_score)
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

Only the logistic regression needs the scaled features. A tree compares one feature at a time, so it works with the raw values.

```python
scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
dummy = DummyClassifier(strategy='most_frequent').fit(X_train, y_train)
lr    = LogisticRegression(max_iter=1000, random_state=42).fit(X_tr_sc, y_train)
dt    = DecisionTreeClassifier(max_depth=5, random_state=42).fit(X_train, y_train)
```

## Compare them on the attack class

```python
print("=" * 60)
print("TASK 1 — Model comparison: attack-class metrics")
print("=" * 60)
models_and_preds = [
    ("DummyClassifier",     dummy.predict(X_test)),
    ("LogisticRegression",  lr.predict(X_te_sc)),
    ("DecisionTree",        dt.predict(X_test)),
]
print(f"{'Model':25s} {'Precision':>9} {'Recall':>7} {'F1':>7}")
print("-" * 55)
for name, y_pred in models_and_preds:
    p = precision_score(y_test, y_pred, zero_division=0)
    r = recall_score(y_test, y_pred)
    f = f1_score(y_test, y_pred)
    print(f"{name:25s} {p:>9.3f} {r:>7.3f} {f:>7.3f}")
```

```text
Model                     Precision  Recall      F1
-------------------------------------------------------
DummyClassifier               0.000   0.000   0.000
LogisticRegression            0.928   0.770   0.842
DecisionTree                  0.878   0.790   0.832
```

These functions score class 1, the attacks. With `average='macro'` you would get the mean of both classes instead, which looks better and says less.

Compare the two trained models. Alerts of the regression are more often real, and the tree finds slightly more attacks. The dummy scores zero in every column, although its accuracy is 95%.

## Read the full report

```python
print("\n" + "=" * 60)
print("TASK 2 — Full classification report")
print("=" * 60)
y_pred_lr = lr.predict(X_te_sc)
print(classification_report(y_test, y_pred_lr,
                            target_names=['benign', 'attack']))
print("To catch every attack: optimise RECALL for attack class")
print("To minimise false alarms: optimise PRECISION for attack class")
```

Go straight to the row `attack`: 0.93, 0.77 and 0.84. The weighted average below it says 0.98 and hides the missed attacks.

## Move the threshold

`predict` always cuts at 0.5. With `predict_proba` you get the probabilities and cut wherever you like. The loop tries nine thresholds and stores both scores for each.

```python
print("\n" + "=" * 60)
print("TASK 3 — Precision and recall across thresholds")
print("=" * 60)
probs = lr.predict_proba(X_te_sc)[:, 1]
thresholds = np.arange(0.1, 1.0, 0.1)
precisions, recalls = [], []
for t in thresholds:
    y_pred_t = (probs >= t).astype(int)
    precisions.append(precision_score(y_test, y_pred_t, zero_division=0))
    recalls.append(recall_score(y_test, y_pred_t))
plt.figure(figsize=(9, 5))
plt.plot(thresholds, precisions, 'b-o', label='Precision')
plt.plot(thresholds, recalls,    'r-s', label='Recall')
plt.axvline(0.5, color='grey', linestyle='--', alpha=0.7,
            label='Default threshold')
plt.xlabel('Decision Threshold')
plt.ylabel('Score')
plt.title('Precision and Recall vs Threshold')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()
```

The two lines cross. From 0.1 to 0.9, precision climbs from 0.617 to 0.984 and recall falls from 0.920 to 0.600. No threshold gives you both; the last lab of this lesson shows how to choose.

## Bonus: let recall count more

`beta=2` tells the score that recall matters more than precision.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — F1 vs F2 score")
print("=" * 60)
print(f"{'Model':25s} {'F1':>7} {'F2':>7}")
print("-" * 42)
for name, y_pred in models_and_preds:
    f1 = f1_score(y_test, y_pred, zero_division=0)
    f2 = fbeta_score(y_test, y_pred, beta=2, zero_division=0)
    print(f"{name:25s} {f1:>7.3f} {f2:>7.3f}")
```

```text
Model                          F1      F2
------------------------------------------
DummyClassifier             0.000   0.000
LogisticRegression          0.842   0.797
DecisionTree                0.832   0.806
```

The winner changes, because the tree catches two attacks more. Two of 100 is a small difference, so do not call the tree the better model yet.

## Try it yourself

Add a fourth model that flags everything: `("FlagAll", np.ones(len(y_test), dtype=int))`. Guess its precision, recall and F1 before you run it. You should get 0.050, 1.000 and 0.095.
