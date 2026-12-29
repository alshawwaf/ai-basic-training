# Lab -- Exercise 4: Depth and Overfitting

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_depth_and_overfitting.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np                                    # NumPy: array math
import pandas as pd                                   # pandas: tabular data
import matplotlib.pyplot as plt                       # matplotlib: plotting
from sklearn.tree import DecisionTreeClassifier       # the tree algorithm
from sklearn.model_selection import train_test_split  # holdout-set helper
from sklearn.metrics import classification_report     # precision/recall/F1 per class
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. The four traffic types overlap, and about 8% of the rows get a random label to act as labelling mistakes. All four labs of this lesson use the same data. Add the code after the imports:

```python
np.random.seed(42)
n_per_class = 500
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
df = make_traffic()
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES    = ['connection_rate', 'bytes_sent', 'bytes_received',
               'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']
X = df[FEATURES]  # 6 numeric features
y = df['label']   # 0..3 attack class
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y  # stratified 80/20 split
)
```

---

## Step 4: Depth Sweep (Depths 1 to 15)

For each depth from 1 to 15: - Train a new DecisionTreeClassifier with that max_depth - Record training accuracy and test accuracy

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Depth sweep (max_depth 1 to 15)")
print("=" * 60)
depths = range(1, 16)           # 15 different tree complexities
train_accs, test_accs = [], []  # collect both metrics for plotting later
print(f"{'Depth':>5} | {'Train Acc':>9} | {'Test Acc':>8} | {'Gap':>6}")
print("-" * 40)
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, random_state=42)
    m.fit(X_train, y_train)
    tr = m.score(X_train, y_train)  # how well it fits seen data
    te = m.score(X_test,  y_test)   # how well it generalises
    train_accs.append(tr)
    test_accs.append(te)
    # Gap = train - test → grows as the tree memorises training noise (overfitting)
    print(f"{d:>5} | {tr:>9.3f} | {te:>8.3f} | {tr-te:>6.3f}")
```

Run your file. You should see:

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

Read the table in three parts:

- **Depths 1 to 3, underfitting:** both accuracies are low and rise together.
- **Depths 4 to 9, the plateau:** test accuracy stays between 0.858 and 0.877.
- **Depths 10 to 15, overfitting:** training accuracy climbs to 0.983 while test accuracy falls to about 0.81. The gap grows from 0.007 at depth 6 to 0.170 at depth 15.

The gap is slightly negative at depths 1 to 4. That is chance: this test set happened to be a little easier than the training set.

---

## Step 5: Find the Sweet Spot

Identify the depth with the highest test accuracy. If two depths tie, `np.argmax` picks the smaller one, which is also the simpler tree.

```python
print("\n" + "=" * 60)
print("TASK 2 — Find the optimal depth")
print("=" * 60)
# np.argmax → index of the highest test score; depths[index] → the matching depth value
best_test_depth = depths[np.argmax(test_accs)]  # need to run Task 1 first
best_test_acc   = max(test_accs)
print(f"Best test accuracy: {best_test_acc:.3f} at depth={best_test_depth}")
print(f"Recommended max_depth: {best_test_depth}")
```

```text
Best test accuracy: 0.877 at depth=6
Recommended max_depth: 6
```

Choosing the depth on the test set is a shortcut to keep this lab short. Lesson 2.4 does it properly with a validation set.

---

## Step 6: Plot the Depth Sweep

Create a line plot: - x-axis: depth (1 to 15) - y-axis: accuracy

```python
print("\n" + "=" * 60)
print("TASK 3 — Train vs test accuracy plot")
print("=" * 60)
print("Depth sweep plot created.")
fig, ax = plt.subplots(figsize=(10, 6))
# Solid blue line = training, dashed red = test — the gap between them is what matters
ax.plot(list(depths), train_accs, 'b-o', label='Training accuracy', markersize=4)
ax.plot(list(depths), test_accs,  'r--o', label='Test accuracy', markersize=4)
# Vertical green line marks the best depth — visual sweet spot
ax.axvline(x=best_test_depth, color='green', linestyle=':', label=f'Sweet spot (depth={best_test_depth})')
ax.set_xlabel('max_depth')
ax.set_ylabel('Accuracy')
ax.set_title('Decision Tree: Depth vs Accuracy (Overfitting Diagnostic)')
ax.legend()
ax.grid(True, alpha=0.3)  # subtle gridlines for readability
plt.tight_layout()
plt.show()
```

---

## Step 7: TASK 4 (BONUS) — Compare Underfit vs Good Fit vs Overfit

Train three models: depth=1 (underfit), the best depth from step 5 (good), depth=15 (overfit). Print classification_report for each on the test set. Comment on how the per-class metrics change.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Underfit vs good fit vs overfit")
print("=" * 60)
# Three depths chosen to show the U-shape: too shallow, just right, too deep
for depth, label in [(1, "Underfit"), (best_test_depth, "Good fit"), (15, "Overfit")]:
    m = DecisionTreeClassifier(max_depth=depth, random_state=42)
    m.fit(X_train, y_train)
    y_pred = m.predict(X_test)
    print(f"\n--- depth={depth} ({label}) ---")
    # Per-class metrics highlight WHICH classes suffer at each depth
    print(classification_report(y_test, y_pred, target_names=CLASS_NAMES, zero_division=0))
```

```text
--- depth=1 (Underfit) ---
              precision    recall  f1-score   support

      benign       0.00      0.00      0.00        97
   port_scan       0.00      0.00      0.00        98
       exfil       0.33      1.00      0.50       103
         DoS       0.97      0.87      0.92       102

    accuracy                           0.48       400
   macro avg       0.33      0.47      0.35       400
weighted avg       0.33      0.48      0.36       400

--- depth=6 (Good fit) ---
              precision    recall  f1-score   support

      benign       0.83      0.81      0.82        97
   port_scan       0.84      0.98      0.91        98
       exfil       0.90      0.85      0.88       103
         DoS       0.95      0.86      0.90       102

    accuracy                           0.88       400
   macro avg       0.88      0.88      0.88       400
weighted avg       0.88      0.88      0.88       400

--- depth=15 (Overfit) ---
              precision    recall  f1-score   support

      benign       0.73      0.71      0.72        97
   port_scan       0.85      0.87      0.86        98
       exfil       0.83      0.83      0.83       103
         DoS       0.83      0.83      0.83       102

    accuracy                           0.81       400
   macro avg       0.81      0.81      0.81       400
weighted avg       0.81      0.81      0.81       400
```

The depth-1 tree can only name two classes, so benign and port_scan get no predictions at all. At depth 15 the F1 score is lower than at depth 6 for every class. Benign drops the most, from 0.82 to 0.72.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching [solution_depth_and_overfitting.py](solution_depth_and_overfitting.py) file if anything looks different.

---

## Where next

- **Read the lecture:** [Exercise 4: Depth and Overfitting](lecture.md)
- **Solution script:** [solution_depth_and_overfitting.py](solution_depth_and_overfitting.py)
- **Next lesson:** [Lesson 1.5: Model Evaluation](../../05_model_evaluation/README.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
