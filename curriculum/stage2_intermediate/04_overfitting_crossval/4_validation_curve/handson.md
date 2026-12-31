# Lab: Validation Curve

You sweep the depth of a tree and the size of a forest with one function, draw both curves and measure what overfitting costs. Add each block to the same file and run the file after each step.

## Step 1: Create the data

Create a file `04_validation_curve.py` with the imports:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, validation_curve
```

The connections are synthetic. Benign traffic and attacks overlap, so no single feature separates them:

```python
np.random.seed(42)
n_per = 1000
benign = pd.DataFrame({
    'connection_rate': np.random.normal(20, 8, n_per).clip(1, 60),
    'bytes_sent': np.random.normal(8000, 3000, n_per).clip(100, 30000),
    'bytes_received': np.random.normal(8000, 2500, n_per).clip(100, 20000),
    'unique_dest_ports': np.random.poisson(4, n_per).clip(1, 20),
    'duration_seconds': np.random.normal(30, 10, n_per).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per),
    'label': 0})
attack = pd.DataFrame({
    'connection_rate': np.random.normal(35, 12, n_per).clip(1, 120),
    'bytes_sent': np.random.normal(14000, 5000, n_per).clip(100, 60000),
    'bytes_received': np.random.normal(5000, 2500, n_per).clip(0, 20000),
    'unique_dest_ports': np.random.normal(10, 4, n_per).clip(1, 40).astype(int),
    'duration_seconds': np.random.normal(18, 10, n_per).clip(0.1, 120),
    'failed_connections': np.random.poisson(2.5, n_per),
    'label': 1})
```

The next block mixes the rows, flips about 10% of the labels and sets 400 test rows aside. They stay closed in this lab.

```python
df = pd.concat([benign, attack], ignore_index=True)
df = df.sample(frac=1, random_state=42)
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]
y = df['label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
```

## Step 2: Sweep the depth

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

These are four of the twenty rows:

```text
 Depth | Train mean |   Val mean
----------------------------------
     1 |      0.783 |      0.777
     3 |      0.854 |      0.832
     6 |      0.901 |      0.838
    20 |      0.996 |      0.762
```

Compare depths 3 and 6. Training gains almost five points, validation less than one. Most of what the extra questions learned is of no use on new data.

> **Warning:** Take the mean along `axis=1`, across the folds. With `axis=0` you average over the depths and get five numbers without a meaning.

## Step 3: Draw the curve with its bands

Prepare the spread and the best depth first:

```python
print("\n" + "=" * 60)
print("TASK 2 — Plot validation curve with std bands")
print("=" * 60)

train_std = train_scores.std(axis=1)
val_std   = val_scores.std(axis=1)
best_depth = param_range[np.argmax(val_mean)]
```

Then draw both lines, each with a band of one standard deviation:

```python
plt.figure(figsize=(10, 6))
plt.plot(param_range, train_mean, 'b-o', label='Training score')
plt.fill_between(param_range, train_mean - train_std,
                 train_mean + train_std, alpha=0.15, color='blue')
plt.plot(param_range, val_mean, 'r-o', label='Validation score')
plt.fill_between(param_range, val_mean - val_std,
                 val_mean + val_std, alpha=0.15, color='red')
plt.axvline(best_depth, color='green', linestyle='--',
            label=f'Best depth = {best_depth}')
plt.xlabel('max_depth')
plt.ylabel('Accuracy')
plt.title('Validation Curve — DecisionTreeClassifier (max_depth)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('lesson2_4_ex4_val_curve_tree.png')
plt.show()
print("Validation curve plot saved.")
```

## Step 4: Measure what overfitting costs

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

At depth 6 the gap is 0.064. At depth 20 it is 0.233, and validation has lost almost eight points. A forest does not pay this price, as the last step shows.

## Step 5: Bonus, the curve of a forest

This step trains 35 forests and takes a little longer.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Validation curve for RandomForest n_estimators")
print("=" * 60)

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
```

Validation rises from 0.856 with 10 trees to 0.866 with 25, then stays between 0.866 and 0.870. The training score is 1.000 from 75 trees on, yet validation does not fall. Averaging many trees cancels their individual mistakes. Draw it:

```python
plt.figure(figsize=(10, 5))
plt.plot(rf_range, train_rf_mean, 'b-o', label='Train')
plt.plot(rf_range, val_rf_mean, 'r-o', label='Validation')
plt.xlabel('n_estimators')
plt.ylabel('Accuracy')
plt.title('Validation Curve — RandomForest (n_estimators)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('lesson2_4_ex4_val_curve_rf.png')
plt.show()
print("RandomForest validation curve plot saved.")
```

## Check your work

Compare your script with the solution. It contains the same steps and prints the same numbers. For a sweep of your own, change `scoring` to `'recall'` and see whether the best depth moves.
