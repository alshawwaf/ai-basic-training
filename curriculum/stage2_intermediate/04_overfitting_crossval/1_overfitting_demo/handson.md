# Lab: Train, Validation, Test

You cut the data into three parts, train one tree for each depth from 1 to 20, and find the depth where memorising begins. Add each block to the same file and run the file after each step.

## Step 1: Create the data

Create a file `01_overfitting_demo.py` with the imports:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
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

The next block mixes the rows and flips about 10% of the labels, because real labels contain mistakes too. A score far above 0.90 is therefore only possible by memorising those mistakes.

```python
df = pd.concat([benign, attack], ignore_index=True)
df = df.sample(frac=1, random_state=42)
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]
y = df['label']
```

## Step 2: Split into three parts

```python
print("=" * 60)
print("TASK 1 — Three-way split")
print("=" * 60)

X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.25, random_state=42, stratify=y_temp)

print(f"Train size:      {len(X_train)} ({len(X_train)/len(X)*100:.0f}%)")
print(f"Validation size: {len(X_val)}  ({len(X_val)/len(X)*100:.0f}%)")
print(f"Test size:       {len(X_test)}  ({len(X_test)/len(X)*100:.0f}%)")
```

You should see 1200 (60%), 400 (20%) and 400 (20%). The second split takes 0.25 of the remaining 80%, which is 20% of all rows.

> **Warning:** Do not score anything on `X_test` before the depth is chosen. If you choose the depth with the test set, the final score is too good to be true.

## Step 3: Sweep the depth

```python
print("\n" + "=" * 60)
print("TASK 2 — Depth sweep")
print("=" * 60)

depths = range(1, 21)
train_accs, val_accs = [], []

print(f"{'Depth':>5} | {'Train':>7} | {'Val':>7} | {'Gap':>6}")
print("-" * 35)
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, random_state=42)
    m.fit(X_train, y_train)
    tr = m.score(X_train, y_train)
    va = m.score(X_val, y_val)
    train_accs.append(tr)
    val_accs.append(va)
    print(f"{d:>5} | {tr:>7.3f} | {va:>7.3f} | {tr - va:>6.3f}")
```

These are four of the twenty rows:

```text
Depth |   Train |     Val |    Gap
-----------------------------------
    1 |   0.767 |   0.787 | -0.020
    5 |   0.882 |   0.863 |  0.019
   10 |   0.951 |   0.825 |  0.126
   20 |   1.000 |   0.787 |  0.213
```

Read the table from top to bottom. The training score only ever rises. The validation score turns back after depth 5, and from there on the gap grows. The gap at depth 1 is negative by chance: these validation rows were slightly easier than the training rows.

## Step 4: Draw the two lines

```python
print("\n" + "=" * 60)
print("TASK 3 — Overfitting plot")
print("=" * 60)

best_depth = list(depths)[np.argmax(val_accs)]
print(f"Best validation accuracy at depth={best_depth}: {max(val_accs):.3f}")

plt.figure(figsize=(10, 6))
plt.plot(list(depths), train_accs, 'b-o', label='Training', markersize=4)
plt.plot(list(depths), val_accs, 'r--s', label='Validation', markersize=4)
plt.axvline(best_depth, color='green', linestyle=':',
            label=f'Sweet spot (depth={best_depth})')
plt.xlabel('max_depth')
plt.ylabel('Accuracy')
plt.title('Overfitting Demo: Train vs Validation Accuracy')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('lesson2_4_ex1_overfitting.png')
plt.show()
print("Overfitting plot saved.")
```

The best depth is 5, with 0.863. Right of the green line only the training score still rises.

## Step 5: Bonus, the gap at key depths

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Gap at key depths")
print("=" * 60)

key_depths = [1, 5, 10, 20]
print(f"{'Depth':>5} | {'Train':>7} | {'Val':>7} | {'Gap':>8}")
print("-" * 36)
for d in key_depths:
    tr = train_accs[d - 1]
    va = val_accs[d - 1]
    print(f"{d:>5} | {tr:>7.3f} | {va:>7.3f} | {tr - va:>8.3f}")
```

From depth 5 to depth 20 the gap grows more than tenfold, from 0.019 to 0.213.

## Check your work

Compare your script with the solution. It contains the same steps and prints the same numbers.

To finish properly, train depth 5 once more and score it on `X_test`. You get 0.848, a little below the 0.863 of the winner. The solution leaves this step out.
