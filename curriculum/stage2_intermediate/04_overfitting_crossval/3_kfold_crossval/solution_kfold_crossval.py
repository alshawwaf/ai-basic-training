# Exercise 3 — K-Fold Cross-Validation
#
# Goal: See why cross-validation gives a more reliable performance
#       estimate than a single train/test split, compare 5-fold vs
#       10-fold, and use CV to find the best tree depth.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import (train_test_split, cross_val_score,
                                     StratifiedKFold)

np.random.seed(42)

# ── Generate network traffic dataset (self-contained) ────────────────────────
# The two classes overlap on purpose, so no single feature separates them.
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

df = pd.concat([benign, attack], ignore_index=True).sample(frac=1, random_state=42)

# Real labels are never perfect: about 10% of the flows are mislabelled.
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]
y = df['label']

X_train_all, X_test, y_train_all, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

# ============================================================
# TASK 1 — Single split vs 5-fold CV
# ============================================================
# A single split gives one accuracy number that depends on which
# samples ended up in test. Cross-validation averages over 5 different
# splits, giving a mean AND a standard deviation — much more reliable.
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
print(f"5-fold CV mean:          {cv5_scores.mean():.3f} +/- {cv5_scores.std():.3f}")
print(f"Individual fold scores:  {cv5_scores.round(3)}")

# ============================================================
# TASK 2 — 5-fold vs 10-fold CV
# ============================================================
# More folds = each fold's validation set is smaller, so the fold scores
# usually spread more (higher std), but you average over more of them.
# The two means should agree closely.
print("\n" + "=" * 60)
print("TASK 2 — 5-fold vs 10-fold CV")
print("=" * 60)

model = DecisionTreeClassifier(max_depth=5, random_state=42)
for cv_k in [5, 10]:
    scores = cross_val_score(model, X_train_all, y_train_all, cv=cv_k)
    print(f"{cv_k}-fold CV: mean={scores.mean():.3f}, std={scores.std():.4f}")

# ============================================================
# TASK 3 — 5-fold CV across depths
# ============================================================
# Sweep max_depth 1-15 using 5-fold CV. Plot mean +/- 1 std to find
# the depth that generalises best. This replaces the manual
# train/val split from Exercise 1.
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

# ============================================================
# TASK 4 (BONUS) — Verify stratification
# ============================================================
# StratifiedKFold ensures each fold has approximately the same class
# ratio as the full dataset. This is critical for imbalanced problems
# (e.g., 1% attack rate). Here the dataset is close to balanced, so
# every fold should show ~0.500 attack rate.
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

print("\n--- Exercise 3 complete. Move to ../4_validation_curve/solution_validation_curve.py ---")
