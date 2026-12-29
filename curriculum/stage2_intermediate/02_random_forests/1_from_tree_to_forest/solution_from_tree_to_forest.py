# Exercise 1 — From Tree to Forest
#
# Goal: See why a single unlimited decision tree overfits, how manual
#       bagging (bootstrap aggregation) improves things, and how
#       averaging many trees reduces variance.

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ── Generate synthetic PE file features (same block as in the lab) ───────────
np.random.seed(42)
n = 8000
# Shared "build style" of each file: it moves entropy, virtual size and code size together
style = np.random.normal(0, 1, n)
s_ben, s_mal = style[:n//2], style[n//2:]
benign = pd.DataFrame({
    'file_entropy': (5.7 + 0.75*s_ben + np.random.normal(0, 0.25, n//2)).clip(3, 8),
    'num_sections': np.random.poisson(4, n//2).clip(2, 15),
    'num_imports': np.random.normal(80, 30, n//2).clip(0, 200).astype(int),
    'has_packer_sig': (np.random.rand(n//2) < 0.05).astype(int),
    'virtual_size_ratio': (1.6 + 0.55*s_ben + np.random.normal(0, 0.2, n//2)).clip(0.5, 8),
    'code_section_size': (50000 + 19000*s_ben + np.random.normal(0, 6000, n//2)).clip(500, 200000).astype(int),
    'import_entropy': np.random.normal(4.2, 0.8, n//2).clip(0.5, 6),
    'label': 0
})
malware = pd.DataFrame({
    'file_entropy': (6.7 + 0.75*s_mal + np.random.normal(0, 0.25, n//2)).clip(3, 8),
    'num_sections': np.random.poisson(5, n//2).clip(2, 15),
    'num_imports': np.random.normal(55, 30, n//2).clip(0, 200).astype(int),
    'has_packer_sig': (np.random.rand(n//2) < 0.68).astype(int),
    'virtual_size_ratio': (2.3 + 0.55*s_mal + np.random.normal(0, 0.2, n//2)).clip(0.5, 8),
    'code_section_size': (35000 + 19000*s_mal + np.random.normal(0, 6000, n//2)).clip(500, 200000).astype(int),
    'import_entropy': np.random.normal(3.6, 0.8, n//2).clip(0.5, 6),
    'label': 1
})
df = pd.concat([benign, malware], ignore_index=True)
# Label noise: about 15% of the files carry the wrong verdict, as can happen in real feeds
wrong = np.random.rand(n) < 0.15
df.loc[wrong, 'label'] = 1 - df.loc[wrong, 'label']
df = df.sample(frac=1, random_state=42)
FEATURES = ['file_entropy', 'num_sections', 'num_imports', 'has_packer_sig',
            'virtual_size_ratio', 'code_section_size', 'import_entropy']
X = df[FEATURES]
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ============================================================
# TASK 1 — Single tree with no depth limit
# ============================================================
# An unlimited tree grows until every training sample is perfectly classified.
# This memorises noise — great on train, poor on test.
print("=" * 60)
print("TASK 1 — Single tree with no depth limit")
print("=" * 60)

tree_unlimited = DecisionTreeClassifier(max_depth=None, random_state=42)
tree_unlimited.fit(X_train, y_train)

train_acc = accuracy_score(y_train, tree_unlimited.predict(X_train))
test_acc  = accuracy_score(y_test, tree_unlimited.predict(X_test))
gap       = train_acc - test_acc

print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"Overfit gap:       {gap:.3f}")
print(f"\nTraining accuracy of 1.000 is suspicious — the tree memorised the training set.")

# ============================================================
# TASK 2 — Manual bagging demo
# ============================================================
# Create 10 bootstrap samples (sampling with replacement), train one
# tree on each, and average their predictions. This is bagging by hand.
print("\n" + "=" * 60)
print("TASK 2 — Manual bagging (10 trees)")
print("=" * 60)

n_trees_manual = 10
predictions = np.zeros((len(X_test), n_trees_manual))

for i in range(n_trees_manual):
    # Bootstrap sample: sample N rows WITH replacement
    boot_idx = np.random.choice(len(X_train), size=len(X_train), replace=True)
    X_boot = X_train.iloc[boot_idx]
    y_boot = y_train.iloc[boot_idx]

    tree = DecisionTreeClassifier(max_depth=None, random_state=i)
    tree.fit(X_boot, y_boot)
    predictions[:, i] = tree.predict(X_test)

# Majority vote across the 10 trees
ensemble_pred = (predictions.mean(axis=1) > 0.5).astype(int)
bagging_acc   = accuracy_score(y_test, ensemble_pred)

print(f"Manual bagging test accuracy: {bagging_acc:.3f}")
print(f"Single tree test accuracy:    {test_acc:.3f}")
print(f"Improvement from bagging:     {bagging_acc - test_acc:+.3f}")

# ============================================================
# TASK 3 — Show the variance reduction
# ============================================================
# Single trees are unstable: a new training sample -> a clearly different accuracy.
# Random forests are stable: averaging many trees cancels out individual noise.
print("\n" + "=" * 60)
print("TASK 3 — Variance reduction: single trees vs forests")
print("=" * 60)

n_runs = 20

# Each run draws a fresh training sample. The tree and the forest get the same one.
tree_accs = []
forest_accs = []
for i in range(n_runs):
    boot_idx = np.random.choice(len(X_train), size=len(X_train), replace=True)
    X_boot = X_train.iloc[boot_idx]
    y_boot = y_train.iloc[boot_idx]

    t = DecisionTreeClassifier(max_depth=None, random_state=i)
    t.fit(X_boot, y_boot)
    tree_accs.append(accuracy_score(y_test, t.predict(X_test)))

    rf = RandomForestClassifier(n_estimators=100, random_state=i, n_jobs=-1)
    rf.fit(X_boot, y_boot)
    forest_accs.append(accuracy_score(y_test, rf.predict(X_test)))

tree_accs   = np.array(tree_accs)
forest_accs = np.array(forest_accs)

print(f"20 single trees:   mean={tree_accs.mean():.3f}, std={tree_accs.std():.3f}  <- high variance!")
print(f"20 random forests: mean={forest_accs.mean():.3f}, std={forest_accs.std():.3f}  <- much more stable")
print(f"\nStd ratio: {tree_accs.std() / forest_accs.std():.1f}x higher for single trees")

# ============================================================
# TASK 4 (BONUS) — OOB score
# ============================================================
# Out-of-bag: each bootstrap sample leaves ~37% of training rows unused.
# Those unused rows serve as a free validation set. oob_score_ approximates
# test accuracy without needing a separate hold-out set.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — OOB score")
print("=" * 60)

rf_oob = RandomForestClassifier(n_estimators=200, oob_score=True,
                                 random_state=42, n_jobs=-1)
rf_oob.fit(X_train, y_train)

oob_score  = rf_oob.oob_score_
test_score = accuracy_score(y_test, rf_oob.predict(X_test))

print(f"OOB score:    {oob_score:.4f}")
print(f"Test score:   {test_score:.4f}")
print(f"Difference:   {abs(oob_score - test_score):.4f}")
print(f"\nOOB is a reliable proxy for test performance — no extra data needed.")

print("\n--- Exercise 1 complete. Move to ../2_train_random_forest/solution_train_random_forest.py ---")
