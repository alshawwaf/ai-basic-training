# Lab — Exercise 3: Feature Importance

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_feature_importance.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
```

---

## Step 3: Generate the dataset and train the baseline forest

Add this block. It generates the PE file dataset, splits it, and trains a baseline random forest that later tasks build on.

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
rf = RandomForestClassifier(n_estimators=200, oob_score=True, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
```

---

## Step 4: Task 1 — Print sorted feature importances

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Random forest feature importances")
print("=" * 60)

imp_df = pd.DataFrame({'feature': FEATURES, 'importance': rf.feature_importances_})
imp_df = imp_df.sort_values('importance', ascending=False)
print(imp_df.to_string(index=False))
print(f"\nSum: {rf.feature_importances_.sum():.3f} "
      f"{'checkmark' if abs(rf.feature_importances_.sum()-1)<0.001 else 'error'}")
```

Run your file. You should see:

```
TASK 1 — Random forest feature importances
============================================================
            feature  importance
        num_imports    0.188698
        num_exports    0.178752
 virtual_size_ratio    0.120429
 suspicious_strings    0.114434
       file_entropy    0.086162
has_valid_signature    0.080460
    packer_detected    0.053233
     has_debug_info    0.048590
  uses_network_dlls    0.029453
       num_sections    0.026317
  code_section_size    0.026302
       file_size_kb    0.023827
   uses_crypto_dlls    0.023344

Sum: 1.000 checkmark
```

---

## Step 5: Task 2 — Stability comparison (20 runs each)

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 2 — Importance stability (20 runs each)")
print("=" * 60)

tree_imps, forest_imps = [], []
for seed in range(20):
    # each single tree gets its own bootstrap sample (rows drawn with replacement)
    idx = np.random.default_rng(seed).integers(0, len(X_train), len(X_train))
    t = DecisionTreeClassifier(max_depth=None, random_state=seed)
    t.fit(X_train.iloc[idx], y_train.iloc[idx])
    tree_imps.append(t.feature_importances_)
    # a forest draws the samples for its trees by itself
    rf_i = RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)
    rf_i.fit(X_train, y_train)
    forest_imps.append(rf_i.feature_importances_)
tree_stds   = np.std(tree_imps, axis=0)
forest_stds = np.std(forest_imps, axis=0)
print(f"{'Feature':22s} {'Tree Std':>10} {'Forest Std':>12}")
print("-" * 48)
for feat, ts, fs in zip(FEATURES, tree_stds, forest_stds):
    print(f"{feat:22s} {ts:>10.4f} {fs:>12.4f}")
print(f"{'Mean':22s} {tree_stds.mean():>10.4f} {forest_stds.mean():>12.4f}")
print(f"Forest importances are {tree_stds.mean() / forest_stds.mean():.1f}x more stable")
```

Run your file. You should see forest stds that are about 6x smaller than tree stds on average (3x to 13x, depending on the feature):

```
TASK 2 — Importance stability (20 runs each)
============================================================
Feature                  Tree Std   Forest Std
------------------------------------------------
file_entropy               0.0135       0.0045
num_sections               0.0083       0.0011
num_imports                0.0638       0.0087
num_exports                0.0760       0.0070
...
Mean                       0.0223       0.0036
Forest importances are 6.2x more stable
```

---

## Step 6: Task 3 — Bar chart with error bars

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 3 — Feature importance bar chart with error bars")
print("=" * 60)

mean_imps = np.mean(forest_imps, axis=0)
std_imps  = np.std(forest_imps, axis=0)
order = np.argsort(mean_imps)
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh([FEATURES[i] for i in order], mean_imps[order],
        xerr=std_imps[order], capsize=4, color='steelblue', alpha=0.8)
ax.set_xlabel('Feature Importance (mean +/- std over 20 runs)')
ax.set_title('Random Forest Feature Importance — PE Malware Classifier')
plt.tight_layout()
plt.show()

print("Bar chart created.")
```

---

## Step 7: Task 4 (BONUS) — Top-4 feature selection

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Top-4 feature selection")
print("=" * 60)

top4 = imp_df.nlargest(4, 'importance')['feature'].tolist()
print(f"Top-4 features: {top4}")
rf_top4 = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
rf_top4.fit(X_train[top4], y_train)
acc_full = rf.score(X_test, y_test)
acc_top4 = rf_top4.score(X_test[top4], y_test)
print(f"Full model (13 features): {acc_full:.3f}")
print(f"Top-4 model (4 features): {acc_top4:.3f}")
print(f"Accuracy drop:            {acc_full - acc_top4:.3f}")

print("\n--- Exercise 3 complete. Move to 04_tune_the_forest.py ---")
```

Run your file. You should see:

```
TASK 4 (BONUS) — Top-4 feature selection
============================================================
Top-4 features: ['num_imports', 'num_exports', 'virtual_size_ratio', 'suspicious_strings']
Full model (13 features): 0.938
Top-4 model (4 features): 0.877
Accuracy drop:            0.062
```

The four strongest features alone lose 6 points: part of the signal sits in the weaker ones.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file (`solution_feature_importance.py`) if anything looks different.
