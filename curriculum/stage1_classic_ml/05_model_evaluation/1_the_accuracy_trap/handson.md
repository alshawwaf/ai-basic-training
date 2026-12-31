# The Baseline to Beat

You build the data for this lesson, train a model that ignores it, and then a real one. At the end you know why 3.6 points of accuracy can be the difference between no detection and a useful one. Work from top to bottom in one file, `01_the_accuracy_trap.py`.

## Import what you need

```python
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, recall_score
from sklearn.preprocessing import StandardScaler
```

## Create the network events

You simulate 10,000 events with three features. Attacks have a higher connection rate, fewer bytes and more ports, but the two groups overlap. 20 labels are wrong on purpose, as in real alert data. All five labs of this lesson use these events.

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

`stratify=y` keeps the share of attacks at 5% in both parts. Without it, a random split of rare events can give you too few attacks to test on.

## Count the classes first

```python
print("=" * 60)
print("TASK 1 — Class imbalance in the dataset")
print("=" * 60)
unique, counts = np.unique(y, return_counts=True)
total = len(y)
for cls, count in zip(unique, counts):
    name = "benign" if cls == 0 else "attack"
    print(f"{name}: {count:5d} ({count/total*100:.1f}%)")
```

```text
benign:  9500 (95.0%)
attack:   500 (5.0%)
```

Make this your first step in every project. The larger share is the accuracy you get for free, so you know the number to beat before you train anything.

## Train the baseline

`most_frequent` counts the classes in the training data and then always gives the larger one as its answer. The features play no part.

```python
print("\n" + "=" * 60)
print("TASK 2 — DummyClassifier: the accuracy trap")
print("=" * 60)
dummy = DummyClassifier(strategy='most_frequent', random_state=42)
dummy.fit(X_train, y_train)
dummy_acc = dummy.score(X_test, y_test)
print(f"DummyClassifier accuracy: {dummy_acc:.3f}  ← looks good")
y_pred_dummy = dummy.predict(X_test)
print("\nClassification report:")
print(classification_report(y_test, y_pred_dummy,
                            target_names=['benign', 'attack'],
                            zero_division=0))
```

```text
DummyClassifier accuracy: 0.950  ← looks good

              precision    recall  f1-score   support

      benign       0.95      1.00      0.97      1900
      attack       0.00      0.00      0.00       100
```

Look at the row `attack`: not one of 100 attacks found. The dummy never raises an alert, so its precision is zero divided by zero. `zero_division=0` prints a 0 there and avoids a warning.

## Train a real model and compare

Logistic regression needs scaled features. Fit the scaler on the training data only.

```python
print("\n" + "=" * 60)
print("TASK 3 — DummyClassifier vs LogisticRegression")
print("=" * 60)
scaler = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
lr = LogisticRegression(random_state=42, max_iter=1000)
lr.fit(X_tr_sc, y_train)
lr_acc    = lr.score(X_te_sc, y_test)
lr_recall = recall_score(y_test, lr.predict(X_te_sc))
print(f"{'Model':25s} {'Accuracy':>10} {'Attack Recall':>14}")
print("-" * 52)
print(f"{'DummyClassifier':25s} {dummy_acc:>10.3f} {0.0:>14.3f}")
print(f"{'LogisticRegression':25s} {lr_acc:>10.3f} {lr_recall:>14.3f}")
caught_lr = round(lr_recall * 100)
print(f"\nOf 100 test attacks: Dummy caught 0, LR caught ~{caught_lr}")
```

```text
Model                       Accuracy  Attack Recall
----------------------------------------------------
DummyClassifier                0.950          0.000
LogisticRegression             0.986          0.770

Of 100 test attacks: Dummy caught 0, LR caught ~77
```

The two models are 3.6 points of accuracy apart and 77 attacks apart. If your numbers differ, check that you set the seed and shuffled the rows exactly once.

## Bonus: count a whole day

Assume 10,000 events a day, 5% of them attacks. How many does each model miss?

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Daily missed attacks")
print("=" * 60)
daily_events  = 10_000
attack_rate   = 0.05
daily_attacks = int(daily_events * attack_rate)
print(f"Daily attacks (5% of {daily_events:,}): {daily_attacks}")
for name, recall in [("DummyClassifier", 0.0), ("LogisticRegression", lr_recall)]:
    missed = round(daily_attacks * (1 - recall))
    print(f"  {name:25s}: {missed:3d} / {daily_attacks} missed "
          f"({(1-recall)*100:.0f}%)")
```

```text
Daily attacks (5% of 10,000): 500
  DummyClassifier          : 500 / 500 missed (100%)
  LogisticRegression       : 115 / 500 missed (23%)
```

The trained model is far better, and 115 missed attacks a day are still a lot. The next labs show where they are lost and what it costs to catch more of them.

## Try it yourself

Set `n_attack` to 50 and run the file again. The dummy now scores 0.995. The trained model scores 0.994 and finds none of the 10 attacks in the test set: it has learned to ignore a class that is rare and partly mislabelled. By accuracy alone you would not notice.
