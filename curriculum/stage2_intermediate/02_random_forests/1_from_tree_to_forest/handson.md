# Lab — Exercise 1: From Tree to Forest

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_from_tree_to_forest.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
```

---

## Step 3: Generate the PE file malware dataset

Add this data-generation block. It creates 3000 samples — 1500 benign and 1500 malware PE files with 13 features — and adds noise, so that the two classes overlap as they do in real files.

```python
np.random.seed(42)
n = 3000

def make_pe_features(n_samples, malware=False):
    if malware:
        return {
            'file_entropy':       np.random.normal(7.2, 0.5, n_samples).clip(4, 8),
            'num_sections':       np.random.poisson(6, n_samples).clip(2, 20),
            'num_imports':        np.random.poisson(15, n_samples).clip(0, 60),
            'num_exports':        np.random.poisson(2, n_samples).clip(0, 20),
            'has_debug_info':     np.random.binomial(1, 0.05, n_samples),
            'virtual_size_ratio': np.random.normal(3.5, 1, n_samples).clip(1, 10),
            'uses_network_dlls':  np.random.binomial(1, 0.75, n_samples),
            'uses_crypto_dlls':   np.random.binomial(1, 0.60, n_samples),
            'file_size_kb':       np.random.lognormal(7, 1.5, n_samples).clip(10, 20000),
            'code_section_size':  np.random.lognormal(9, 1, n_samples).clip(100, 500000),
            'suspicious_strings': np.random.poisson(8, n_samples).clip(0, 40),
            'has_valid_signature':np.random.binomial(1, 0.08, n_samples),
            'packer_detected':    np.random.binomial(1, 0.65, n_samples),
        }
    else:
        return {
            'file_entropy':       np.random.normal(5.5, 0.8, n_samples).clip(2, 7.5),
            'num_sections':       np.random.poisson(4, n_samples).clip(1, 8),
            'num_imports':        np.random.poisson(80, n_samples).clip(10, 250),
            'num_exports':        np.random.poisson(30, n_samples).clip(0, 150),
            'has_debug_info':     np.random.binomial(1, 0.60, n_samples),
            'virtual_size_ratio': np.random.normal(1.2, 0.3, n_samples).clip(0.8, 3),
            'uses_network_dlls':  np.random.binomial(1, 0.30, n_samples),
            'uses_crypto_dlls':   np.random.binomial(1, 0.20, n_samples),
            'file_size_kb':       np.random.lognormal(9, 1.2, n_samples).clip(50, 200000),
            'code_section_size':  np.random.lognormal(11, 1, n_samples).clip(1000, 10000000),
            'suspicious_strings': np.random.poisson(1, n_samples).clip(0, 5),
            'has_valid_signature':np.random.binomial(1, 0.80, n_samples),
            'packer_detected':    np.random.binomial(1, 0.05, n_samples),
        }

malware_df = pd.DataFrame(make_pe_features(n // 2, malware=True))
malware_df['label'] = 1
benign_df  = pd.DataFrame(make_pe_features(n // 2, malware=False))
benign_df['label']  = 0

df = pd.concat([malware_df, benign_df], ignore_index=True).sample(frac=1, random_state=42)

FEATURES = [c for c in df.columns if c != 'label']
X = df[FEATURES].astype(float)
y = df['label']

# Add per-feature Gaussian noise so classes overlap (otherwise everything scores 1.000).
rng = np.random.default_rng(13)
X = X + rng.normal(0, X.std(axis=0).values * 1.4, X.shape)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

---

## Step 4: Task 1 — Single unlimited decision tree

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Single unlimited decision tree")
print("=" * 60)

single_tree = DecisionTreeClassifier(max_depth=None, random_state=42)
single_tree.fit(X_train, y_train)
train_acc = single_tree.score(X_train, y_train)
test_acc  = single_tree.score(X_test,  y_test)
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"Overfit gap:       {train_acc - test_acc:.3f}")
```

Run your file. You should see:

```
TASK 1 — Single unlimited decision tree
============================================================
Training accuracy: 1.000
Test accuracy:     0.867
Overfit gap:       0.133
```

---

## Step 5: Task 2 — Manual bagging with 10 trees

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 2 — Manual bagging (10 trees, bootstrap sampling)")
print("=" * 60)

n_trees = 10
all_preds = []
n_train   = len(X_train)
for i in range(n_trees):
    idx = np.random.choice(n_train, n_train, replace=True)   # bootstrap
    X_boot = X_train.iloc[idx]
    y_boot = y_train.iloc[idx]
    t = DecisionTreeClassifier(max_depth=None, random_state=i)
    t.fit(X_boot, y_boot)
    all_preds.append(t.predict(X_test))
# Majority vote: malware if at least half of the trees say so
stacked = np.array(all_preds)   # shape (10, n_test)
y_pred_ensemble = (stacked.mean(axis=0) >= 0.5).astype(int)
ensemble_acc = np.mean(y_pred_ensemble == y_test.values)
print(f"Single tree test accuracy:  {test_acc:.3f}")
print(f"Manual ensemble (10 trees): {ensemble_acc:.3f}")
```

Run your file. You should see:

```
TASK 2 — Manual bagging (10 trees, bootstrap sampling)
============================================================
Single tree test accuracy:  0.867
Manual ensemble (10 trees): 0.905
```

---

## Step 6: Task 3 — Variance comparison (20 trees vs 20 forests)

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 3 — Single tree vs forest: variance comparison")
print("=" * 60)

tree_accs, forest_accs = [], []
for seed in range(20):
    t = DecisionTreeClassifier(max_depth=None, random_state=seed)
    t.fit(X_train, y_train)
    tree_accs.append(t.score(X_test, y_test))
    rf = RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)
    rf.fit(X_train, y_train)
    forest_accs.append(rf.score(X_test, y_test))
print(f"20 single trees:   mean={np.mean(tree_accs):.3f}, std={np.std(tree_accs):.3f}")
print(f"20 random forests: mean={np.mean(forest_accs):.3f}, std={np.std(forest_accs):.3f}")
```

Run your file. You should see:

```
TASK 3 — Single tree vs forest: variance comparison
============================================================
20 single trees:   mean=0.865, std=0.007
20 random forests: mean=0.940, std=0.003
```

The forests are more accurate, and their results vary only about half as much from seed to seed.

---

## Step 7: Task 4 (BONUS) — OOB score

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — OOB score as free validation estimate")
print("=" * 60)

rf_oob = RandomForestClassifier(n_estimators=200, oob_score=True,
                                 random_state=42, n_jobs=-1)
rf_oob.fit(X_train, y_train)
oob  = rf_oob.oob_score_
test = rf_oob.score(X_test, y_test)
print(f"OOB score:   {oob:.3f}")
print(f"Test score:  {test:.3f}")
print(f"Difference:  {abs(oob - test):.3f}  <- small = OOB is reliable")

print("\n--- Exercise 1 complete. Move to 02_train_random_forest.py ---")
```

Run your file. You should see:

```
TASK 4 (BONUS) — OOB score as free validation estimate
============================================================
OOB score:   0.931
Test score:  0.938
Difference:  0.008  <- small = OOB is reliable
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file (`solution_from_tree_to_forest.py`) if anything looks different.
