# Lab: K-Fold Cross-Validation

You measure the same tree with one split, with five folds and with ten folds. Then you let cross-validation choose the depth. Add each block to the same file and run the file after each step.

## Step 1: Create the data

Create a file `03_kfold_crossval.py` with the imports:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import (train_test_split, cross_val_score,
                                     StratifiedKFold)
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

The next block mixes the rows, flips about 10% of the labels and sets 400 test rows aside. A separate validation set is not needed: the folds take over its job.

```python
df = pd.concat([benign, attack], ignore_index=True)
df = df.sample(frac=1, random_state=42)
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]
y = df['label']

X_train_all, X_test, y_train_all, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
```

## Step 2: One split against five folds

```python
print("=" * 60)
print("TASK 1 — Single split vs 5-fold CV")
print("=" * 60)

m = DecisionTreeClassifier(max_depth=5, random_state=42)
m.fit(X_train_all, y_train_all)
single_score = m.score(X_test, y_test)

cv5_scores = cross_val_score(
    DecisionTreeClassifier(max_depth=5, random_state=42),
    X_train_all, y_train_all, cv=5, scoring='accuracy')

print(f"Single test split score: {single_score:.3f}")
print(f"5-fold CV mean:          {cv5_scores.mean():.3f} "
      f"+/- {cv5_scores.std():.3f}")
print(f"Individual fold scores:  {cv5_scores.round(3)}")
```

```text
Single test split score: 0.858
5-fold CV mean:          0.837 +/- 0.015
Individual fold scores:  [0.856 0.844 0.819 0.847 0.819]
```

The single score lies above all five folds. On its own it would have been too optimistic.

> **Warning:** Pass `X_train_all` to `cross_val_score`, not `X`. If the test rows take part in the folds, nothing is left for the final check.

## Step 3: Five folds against ten

```python
print("\n" + "=" * 60)
print("TASK 2 — 5-fold vs 10-fold CV")
print("=" * 60)

model = DecisionTreeClassifier(max_depth=5, random_state=42)
for cv_k in [5, 10]:
    scores = cross_val_score(model, X_train_all, y_train_all, cv=cv_k)
    print(f"{cv_k}-fold CV: mean={scores.mean():.3f}, std={scores.std():.4f}")
```

```text
5-fold CV: mean=0.837, std=0.0154
10-fold CV: mean=0.841, std=0.0173
```

The means agree. The ten scores spread a little more, because each exam has 160 rows instead of 320. That does not make ten folds the worse method: the mean still uses all 1,600 rows.

## Step 4: Let the folds choose the depth

```python
print("\n" + "=" * 60)
print("TASK 3 — 5-fold CV across depths")
print("=" * 60)

depths = range(1, 16)
cv_means, cv_stds = [], []

for d in depths:
    scores = cross_val_score(
        DecisionTreeClassifier(max_depth=d, random_state=42),
        X_train_all, y_train_all, cv=5)
    cv_means.append(scores.mean())
    cv_stds.append(scores.std())

best_d = list(depths)[np.argmax(cv_means)]
print(f"Best depth by CV: {best_d} (mean CV acc = {max(cv_means):.3f})")
```

The best depth is 6 with a mean of 0.838. Now draw the means with a band of one standard deviation:

```python
cv_means_arr = np.array(cv_means)
cv_stds_arr  = np.array(cv_stds)

plt.figure(figsize=(10, 6))
plt.plot(list(depths), cv_means_arr, 'b-o', label='CV mean')
plt.fill_between(list(depths),
                 cv_means_arr - cv_stds_arr,
                 cv_means_arr + cv_stds_arr,
                 alpha=0.2, color='b', label='+/-1 std')
plt.axvline(best_d, color='green', linestyle=':',
            label=f'Best (depth={best_d})')
plt.xlabel('max_depth')
plt.ylabel('CV Accuracy')
plt.title('5-Fold CV Accuracy vs Tree Depth')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('lesson2_4_ex3_cv_depth.png')
plt.show()
print("CV depth plot saved.")
```

Depths 3 to 7 all score between 0.831 and 0.838. The peak is a flat top, not one perfect value. The single validation set of the first lab picked depth 5 instead of 6. Both answers are fine, and neither is proof that its neighbours are worse.

## Step 5: Bonus, check the folds

Stratified folds should all hold the same share of attacks. Count it:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Verify stratification")
print("=" * 60)

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print(f"Overall attack rate: {y_train_all.mean():.3f}")
print(f"\nFold | Attack rate")
print("-" * 22)
for i, (train_idx, val_idx) in enumerate(skf.split(X_train_all, y_train_all)):
    fold_rate = y_train_all.iloc[val_idx].mean()
    print(f"   {i + 1} | {fold_rate:.3f}")
```

The overall rate is 0.501, and every fold lies between 0.500 and 0.503. In this data half of the rows are attacks, so plain folds would do nearly as well. With one attack in a hundred, a plain fold of 320 rows holds about three attacks and sometimes none. Stratified folds share them out evenly.

## Check your work

Compare your script with the solution. It contains the same steps and prints the same numbers.
