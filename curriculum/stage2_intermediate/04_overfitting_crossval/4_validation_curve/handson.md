# Lab -- Exercise 4: Validation Curve — Automatic Parameter Sweep

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_validation_curve.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, validation_curve
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. The benign and attack traffic overlap, and about 10% of the labels are flipped to act as labelling mistakes. A model can only score above roughly 0.90 on this data by memorising those mistakes. Add the code after the imports:

```python
np.random.seed(42)
n_per = 1000
benign = pd.DataFrame({'connection_rate': np.random.normal(20, 8, n_per).clip(1, 60),
    'bytes_sent': np.random.normal(8000, 3000, n_per).clip(100, 30000),
    'bytes_received': np.random.normal(8000, 2500, n_per).clip(100, 20000),
    'unique_dest_ports': np.random.poisson(4, n_per).clip(1, 20),
    'duration_seconds': np.random.normal(30, 10, n_per).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per), 'label':0})
attack = pd.DataFrame({'connection_rate': np.random.normal(35, 12, n_per).clip(1, 120),
    'bytes_sent': np.random.normal(14000, 5000, n_per).clip(100, 60000),
    'bytes_received': np.random.normal(5000, 2500, n_per).clip(0, 20000),
    'unique_dest_ports': np.random.normal(10, 4, n_per).clip(1, 40).astype(int),
    'duration_seconds': np.random.normal(18, 10, n_per).clip(0.1, 120),
    'failed_connections': np.random.poisson(2.5, n_per), 'label':1})
df = pd.concat([benign, attack], ignore_index=True).sample(frac=1, random_state=42)
# About 10% of the labels are wrong, as in real alert data
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]; y = df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
```

---

## Step 4: Run validation_curve() for DecisionTreeClassifier max_depth

Use validation_curve() with: - estimator: DecisionTreeClassifier(random_state=42) - param_name: 'max_depth'

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — validation_curve() for max_depth 1-20")
print("=" * 60)
param_range = np.arange(1, 21)
train_scores, val_scores = validation_curve(
    DecisionTreeClassifier(random_state=42),
    X_train, y_train,
    param_name='max_depth',
    param_range=param_range,
    cv=5, scoring='accuracy')
train_mean = train_scores.mean(axis=1)
val_mean   = val_scores.mean(axis=1)
print(f"{'Depth':>6} | {'Train mean':>10} | {'Val mean':>10}")
print("-" * 34)
for d, tr, va in zip(param_range, train_mean, val_mean):
    print(f"{d:>6} | {tr:>10.3f} | {va:>10.3f}")
```

Run your file. You should see:

```text
 Depth | Train mean |   Val mean
----------------------------------
     1 |      0.783 |      0.777
     2 |      0.826 |      0.804
     3 |      0.854 |      0.832
...
     6 |      0.901 |      0.838
...
    10 |      0.948 |      0.806
...
    20 |      0.996 |      0.762
```

---

## Step 5: Plot train vs val score with std bands

Using the results from Task 1, create a matplotlib plot showing: - Mean train score (blue line) - Mean val score (red line)

```python
print("\n" + "=" * 60)
print("TASK 2 — Plot validation curve with std bands")
print("=" * 60)
train_std = train_scores.std(axis=1)
val_std   = val_scores.std(axis=1)
plt.figure(figsize=(10, 6))
plt.plot(param_range, train_mean, 'b-o', label='Training score')
plt.fill_between(param_range, train_mean - train_std, train_mean + train_std,
                 alpha=0.15, color='blue')
plt.plot(param_range, val_mean, 'r-o', label='Validation score')
plt.fill_between(param_range, val_mean - val_std, val_mean + val_std,
                 alpha=0.15, color='red')
best_depth = param_range[np.argmax(val_mean)]
plt.axvline(best_depth, color='green', linestyle='--',
            label=f'Best depth = {best_depth}')
plt.xlabel('max_depth')
plt.ylabel('Accuracy')
plt.title('Validation Curve — DecisionTreeClassifier (max_depth)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

---

## Step 6: Identify the depth where val score peaks

From your results array: 1. Find the depth with the highest mean validation score 2. Print the train score and val score at that depth

```python
print("\n" + "=" * 60)
print("TASK 3 — Find optimal depth and measure overfitting gap")
print("=" * 60)
best_idx   = np.argmax(val_mean)
best_depth = param_range[best_idx]
print(f"Best depth: {best_depth}")
print(f"  Train accuracy: {train_mean[best_idx]:.3f}")
print(f"  Val accuracy:   {val_mean[best_idx]:.3f}")
print(f"  Overfit gap:    {train_mean[best_idx] - val_mean[best_idx]:.3f}")
print()
print(f"At depth=20:")
print(f"  Train accuracy: {train_mean[-1]:.3f}")
print(f"  Val accuracy:   {val_mean[-1]:.3f}")
print(f"  Overfit gap:    {train_mean[-1] - val_mean[-1]:.3f}")
```

```text
Best depth: 6
  Train accuracy: 0.901
  Val accuracy:   0.838
  Overfit gap:    0.064

At depth=20:
  Train accuracy: 0.996
  Val accuracy:   0.762
  Overfit gap:    0.233
```

---

## Step 7: TASK 4 (BONUS) — Run validation_curve() for RandomForest n_estimators

Repeat Tasks 1-2 but for RandomForestClassifier with: - param_name: 'n_estimators' - param_range: [10, 25, 50, 75, 100, 150, 200]

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Validation curve for RandomForest n_estimators")
print("=" * 60)
print("\n--- Workshop complete. Open solution_validation_curve.py to compare. ---")
rf_range = [10, 25, 50, 75, 100, 150, 200]
train_rf, val_rf = validation_curve(
    RandomForestClassifier(random_state=42),
    X_train, y_train,
    param_name='n_estimators',
    param_range=rf_range,
    cv=5, scoring='accuracy')
train_rf_mean = train_rf.mean(axis=1)
val_rf_mean   = val_rf.mean(axis=1)
print(f"{'Trees':>6} | {'Train':>7} | {'Val':>7}")
print("-" * 26)
for n, tr, va in zip(rf_range, train_rf_mean, val_rf_mean):
    print(f"{n:>6} | {tr:>7.3f} | {va:>7.3f}")

# Plot
plt.figure(figsize=(10, 5))
plt.plot(rf_range, train_rf_mean, 'b-o', label='Train')
plt.plot(rf_range, val_rf_mean, 'r-o', label='Validation')
plt.xlabel('n_estimators'), plt.ylabel('Accuracy')
plt.title('Validation Curve — RandomForest (n_estimators)')
plt.legend(), plt.grid(True, alpha=0.3), plt.tight_layout(), plt.show()
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_validation_curve.py](solution_validation_curve.py)) if anything looks different. The solution uses the same data and prints the same numbers. A few message lines are worded differently, and it also saves its plots as PNG files in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. It gives a best depth of 6 with validation accuracy 0.838 and an overfit gap of 0.064. At depth 20 validation accuracy has dropped to 0.762 and the gap has grown to 0.233. The random forest does not drop: its validation accuracy is 0.856 with 10 trees and stays between 0.866 and 0.870 from 25 to 200 trees.

---

## Where next

- **Read the lecture:** [Exercise 4: Validation Curve](lecture.md)
- **Solution script:** [solution_validation_curve.py](solution_validation_curve.py)
- **Stage project:** [intrusion_detector.py](../../project/intrusion_detector.py)
- **Lesson index:** [Lesson 2.4: Cross-Validation & Overfitting](../README.md)
