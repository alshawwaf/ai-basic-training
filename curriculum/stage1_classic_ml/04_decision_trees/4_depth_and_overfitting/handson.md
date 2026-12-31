# Depth and Overfitting

You train 15 trees, one for each depth, and find the point where more questions stop helping. Work from top to bottom in one file, `04_depth_and_overfitting.py`.

## Bring back the data

If you still have a script from the labs before, copy its data part and only add the imports.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

np.random.seed(42)
n_per_class = 500
```

The generator is the one from the lab How Trees Make Decisions, wrapped in a function. It is long, so it comes in two blocks; the second continues the function of the first.

```python
# Synthetic network traffic: each kind has its own profile
def make_traffic():
    benign = pd.DataFrame({
        'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
        'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
        'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
        'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
        'failed_connections': np.random.poisson(1, n_per_class),
        'label': 0
    })
    port_scan = pd.DataFrame({
        'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
        'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
        'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
        'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
        'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
        'failed_connections': np.random.poisson(4, n_per_class),
        'label': 1
    })
```

```python
    exfil = pd.DataFrame({
        'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
        'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
        'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
        'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
        'failed_connections': np.random.poisson(0.7, n_per_class),
        'label': 2
    })
    dos = pd.DataFrame({
        'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
        'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
        'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
        'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
        'failed_connections': np.random.poisson(3, n_per_class),
        'label': 3
    })
    return pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
        frac=1, random_state=42
    )
```

```python
df = make_traffic()
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES    = ['connection_rate', 'bytes_sent', 'bytes_received',
               'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']
X = df[FEATURES]
y = df['label']
# Hold out 20% for testing; stratify keeps class proportions equal in both splits
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

## Train one tree for each depth

The loop creates a new model in every round. Record both scores; the training score alone cannot show overfitting.

```python
print("=" * 60)
print("TASK 1 — Depth sweep (max_depth 1 to 15)")
print("=" * 60)
# Train a separate tree at each depth from 1 to 15 and record both accuracies
# The gap between train and test accuracy reveals overfitting
depths = range(1, 16)
train_accs, test_accs = [], []
print(f"{'Depth':>5} | {'Train Acc':>9} | {'Test Acc':>8} | {'Gap':>6}")
print("-" * 40)
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, random_state=42)
    m.fit(X_train, y_train)
    tr = m.score(X_train, y_train)
    te = m.score(X_test,  y_test)
    train_accs.append(tr)
    test_accs.append(te)
    print(f"{d:>5} | {tr:>9.3f} | {te:>8.3f} | {tr-te:>6.3f}")
```

Run the file. You should see:

```text
Depth | Train Acc | Test Acc |    Gap
----------------------------------------
    1 |     0.471 |    0.480 | -0.009
    2 |     0.657 |    0.660 | -0.003
    3 |     0.821 |    0.840 | -0.019
    4 |     0.844 |    0.858 | -0.014
    5 |     0.871 |    0.870 |  0.001
    6 |     0.884 |    0.877 |  0.007
    7 |     0.891 |    0.875 |  0.016
    8 |     0.907 |    0.875 |  0.032
    9 |     0.917 |    0.877 |  0.039
   10 |     0.931 |    0.855 |  0.076
   11 |     0.944 |    0.838 |  0.107
   12 |     0.956 |    0.845 |  0.111
   13 |     0.966 |    0.818 |  0.148
   14 |     0.975 |    0.810 |  0.165
   15 |     0.983 |    0.812 |  0.170
```

Up to depth 3 both scores climb together. From 4 to 9 the test score is flat. From 10 on it falls while the training score climbs. The exact best value is 351 of 400, or 87.75%; Python prints 0.877, the lecture rounds to 87.8%.

## Find the best depth

```python
print("\n" + "=" * 60)
print("TASK 2 — Find the optimal depth")
print("=" * 60)
# Pick the depth that gives the highest test accuracy (best generalisation)
best_test_depth = depths[np.argmax(test_accs)]
best_test_acc   = max(test_accs)
print(f"Best test accuracy: {best_test_acc:.3f} at depth={best_test_depth}")
print(f"Recommended max_depth: {best_test_depth}")
```

```text
Best test accuracy: 0.877 at depth=6
Recommended max_depth: 6
```

Depth 9 has the same score. `np.argmax` returns the first of the two, which is also the smaller tree. Do not pick the depth with the smallest gap: depth 1 has hardly any and is wrong half of the time.

## Draw both curves

```python
print("\n" + "=" * 60)
print("TASK 3 — Train vs test accuracy plot")
print("=" * 60)
print("Depth sweep plot created.")
# Where the two curves part, overfitting begins
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(list(depths), train_accs, 'b-o', label='Training accuracy', markersize=4)
ax.plot(list(depths), test_accs,  'r--o', label='Test accuracy', markersize=4)
# Mark the optimal depth with a vertical line
ax.axvline(x=best_test_depth, color='green', linestyle=':',
           label=f'Sweet spot (depth={best_test_depth})')
ax.set_xlabel('max_depth')
ax.set_ylabel('Accuracy')
ax.set_title('Decision Tree: Depth vs Accuracy (Overfitting Diagnostic)')
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

## Bonus: compare three trees class by class

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Underfit vs good fit vs overfit")
print("=" * 60)
# Compare three regimes: too shallow (underfit), just right, too deep (overfit)
for depth, label in [(1, "Underfit"), (best_test_depth, "Good fit"), (15, "Overfit")]:
    m = DecisionTreeClassifier(max_depth=depth, random_state=42)
    m.fit(X_train, y_train)
    y_pred = m.predict(X_test)
    print(f"\n--- depth={depth} ({label}) ---")
    print(classification_report(y_test, y_pred, target_names=CLASS_NAMES,
                                zero_division=0))
```

The reports are long. Compare the column `f1-score`, which combines precision and recall in one number:

| Class | Depth 1 | Depth 6 | Depth 15 |
|:--|--:|--:|--:|
| benign | 0.00 | 0.82 | 0.72 |
| port_scan | 0.00 | 0.91 | 0.86 |
| exfil | 0.50 | 0.88 | 0.83 |
| DoS | 0.92 | 0.90 | 0.83 |

A tree of depth 1 has two leaves, so it can name only two classes. At depth 15 every class is worse than at depth 6. Benign loses most, and that means more false alarms.
