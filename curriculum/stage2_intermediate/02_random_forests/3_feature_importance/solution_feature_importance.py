# Exercise 3 — Feature Importance
#
# Goal: Extract and interpret feature importances from a random forest,
#       measure stability vs a single tree, and try feature selection.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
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
feature_cols = FEATURES

# ============================================================
# TASK 1 — Print forest feature importances
# ============================================================
# feature_importances_ = total Gini reduction each feature contributed
# across all splits in all trees, normalised so they sum to 1.0.
print("=" * 60)
print("TASK 1 — Forest feature importances")
print("=" * 60)

forest = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
forest.fit(X_train, y_train)

imp = pd.Series(forest.feature_importances_, index=feature_cols).sort_values(ascending=False)

print("Feature importances (sorted):")
for feat, val in imp.items():
    print(f"  {feat:<22} {val:.4f}")
print(f"\nSum: {imp.sum():.3f}  (should be 1.000)")

# ============================================================
# TASK 2 — Stability: single tree vs forest
# ============================================================
# Train 20 models, each on a fresh training sample. For each feature, compute
# the std of its importance across runs. The mean forest std is much smaller.
print("\n" + "=" * 60)
print("TASK 2 — Stability: single tree vs forest (20 runs)")
print("=" * 60)

n_runs = 20

# Collect importances across runs
tree_importances   = np.zeros((n_runs, len(feature_cols)))
forest_importances = np.zeros((n_runs, len(feature_cols)))

for i in range(n_runs):
    # Fresh training sample; the tree and the forest get the same one
    boot_idx = np.random.choice(len(X_train), size=len(X_train), replace=True)
    X_boot = X_train.iloc[boot_idx]
    y_boot = y_train.iloc[boot_idx]

    # Single tree
    t = DecisionTreeClassifier(max_depth=None, random_state=i)
    t.fit(X_boot, y_boot)
    tree_importances[i] = t.feature_importances_

    # Random forest
    rf = RandomForestClassifier(n_estimators=100, random_state=i, n_jobs=-1)
    rf.fit(X_boot, y_boot)
    forest_importances[i] = rf.feature_importances_

tree_std   = tree_importances.std(axis=0)
forest_std = forest_importances.std(axis=0)

print(f"{'Feature':<22} {'Tree Std':>10} {'Forest Std':>12}")
print("-" * 46)
for j, feat in enumerate(feature_cols):
    print(f"  {feat:<22} {tree_std[j]:>8.4f}   {forest_std[j]:>10.4f}")

print(f"\nMean std across features:")
print(f"  Single trees: {tree_std.mean():.4f}")
print(f"  Forests:      {forest_std.mean():.4f}")
print(f"  Forest importances are {tree_std.mean()/forest_std.mean():.1f}x more stable")

# ============================================================
# TASK 3 — Top features bar chart with error bars
# ============================================================
# Horizontal bar chart showing mean importance +/- std across 20 forest runs.
print("\n" + "=" * 60)
print("TASK 3 — Top features bar chart (saved to file)")
print("=" * 60)

forest_mean = forest_importances.mean(axis=0)
forest_se   = forest_importances.std(axis=0)

# Sort by mean importance
order = np.argsort(forest_mean)[::-1]

fig, ax = plt.subplots(figsize=(10, 6))
y_pos = range(len(feature_cols))
ax.barh(y_pos, forest_mean[order], xerr=forest_se[order],
        color='steelblue', capsize=3)
ax.set_yticks(y_pos)
ax.set_yticklabels([feature_cols[i] for i in order])
ax.set_xlabel('Mean Gini Importance')
ax.set_title('Feature Importances (20 forest runs, error bars = std)')
ax.invert_yaxis()
plt.tight_layout()
plt.savefig('lesson2_2_feature_importance.png')
plt.show()
print("Plot saved to lesson2_2_feature_importance.png")

# ============================================================
# TASK 4 (BONUS) — Feature selection
# ============================================================
# Keep only the top 4 features. Retrain the forest. Compare accuracy
# to the full-feature model. A small accuracy drop means the remaining
# features contributed little — simpler model, nearly same performance.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Feature selection (top 4 features)")
print("=" * 60)

top4 = imp.head(4).index.tolist()
print(f"Top 4 features: {top4}")

# Full model accuracy
full_acc = accuracy_score(y_test, forest.predict(X_test))

# Top-4 model
rf_top4 = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf_top4.fit(X_train[top4], y_train)
top4_acc = accuracy_score(y_test, rf_top4.predict(X_test[top4]))

print(f"\nFull model accuracy ({len(feature_cols)} features): {full_acc:.3f}")
print(f"Top-4 model accuracy:                     {top4_acc:.3f}")
print(f"Drop: {full_acc - top4_acc:+.3f}")
print("\nA small drop means the top 4 features carry most of the signal.")
print("Simpler models are faster, easier to explain, and less prone to noise.")

print("\n--- Exercise 3 complete. Move to ../4_tune_the_forest/solution_tune_the_forest.py ---")
