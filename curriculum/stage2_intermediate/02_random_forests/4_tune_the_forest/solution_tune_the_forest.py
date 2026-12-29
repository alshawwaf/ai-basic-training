# Exercise 4 — Tune the Forest
#
# Goal: Understand how n_estimators and max_features affect accuracy
#       and training time, find the elbow where more trees stop helping,
#       and identify the cost-effective sweet spot.

import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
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
# TASK 1 — n_estimators learning curve
# ============================================================
# Train forests with increasing tree counts. Record test accuracy and
# wall-clock training time for each. Diminishing returns appear quickly.
print("=" * 60)
print("TASK 1 — n_estimators learning curve")
print("=" * 60)

tree_counts = [1, 5, 10, 25, 50, 100, 200, 500]
accs   = []
times  = []

print(f"{'n_estimators':>12} | {'Test Acc':>8} | {'Train Time (s)':>14}")
print("-" * 42)

for n_trees in tree_counts:
    t0 = time.time()
    rf = RandomForestClassifier(n_estimators=n_trees, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    elapsed = time.time() - t0

    acc = accuracy_score(y_test, rf.predict(X_test))
    accs.append(acc)
    times.append(elapsed)
    print(f"{n_trees:>12} | {acc:>8.3f} | {elapsed:>14.3f}")

# ============================================================
# TASK 2 — Find the elbow
# ============================================================
# The elbow is the smallest forest within 0.5% of the best accuracy.
# Beyond this point, extra trees cost CPU time for negligible gains.
print("\n" + "=" * 60)
print("TASK 2 — Find the elbow")
print("=" * 60)

best_acc = max(accs)
for i in range(len(accs)):
    if best_acc - accs[i] < 0.005:    # within 0.5% of the best
        elbow_idx = i
        break

print(f"Recommended minimum n_estimators: {tree_counts[elbow_idx]}")
print(f"  Accuracy at {tree_counts[elbow_idx]} trees: {accs[elbow_idx]:.3f}")
print(f"  Accuracy at {tree_counts[-1]} trees: {accs[-1]:.3f}")
print(f"  Beyond {tree_counts[elbow_idx]}, the most you can still gain is {best_acc - accs[elbow_idx]:.4f}")

# ============================================================
# TASK 3 — max_features comparison
# ============================================================
# max_features controls how many features each tree considers per split.
# Fewer features = more diverse trees = better ensemble, but each
# individual tree is weaker. 'sqrt' is the standard default. None offers all
# features at every split, which is plain bagging. Rank on the OOB score, so
# the test set is not used for tuning.
print("\n" + "=" * 60)
print("TASK 3 — max_features comparison (n_estimators=100)")
print("=" * 60)

max_features_options = [1, 2, 3, 4, 5, 'sqrt', 'log2', None]
mf_results = []

for mf in max_features_options:
    rf = RandomForestClassifier(n_estimators=100, max_features=mf, oob_score=True,
                                 random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    acc = accuracy_score(y_test, rf.predict(X_test))
    # Average accuracy of the 100 trees taken one at a time
    one_tree = np.mean([t.score(X_test.values, y_test) for t in rf.estimators_])
    mf_results.append((mf, one_tree, rf.oob_score_, acc))

# Sort by OOB score descending
mf_results.sort(key=lambda x: x[2], reverse=True)

print(f"{'max_features':>12} | {'One tree':>8} | {'OOB':>8} | {'Test':>8}")
print("-" * 46)
for mf, one_tree, oob, acc in mf_results:
    marker = " <- default" if mf == 'sqrt' else ""
    print(f"{str(mf):>12} | {one_tree:>8.3f} | {oob:>8.3f} | {acc:>8.3f}{marker}")

# ============================================================
# TASK 4 (BONUS) — Training time vs accuracy tradeoff
# ============================================================
# Scatter plot: x=training time, y=accuracy, each point labelled with n_estimators.
# The sweet spot is high accuracy with low training time.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Training time vs accuracy tradeoff plot")
print("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Left: accuracy vs n_estimators
axes[0].plot(tree_counts, accs, marker='o', color='steelblue')
axes[0].set_xlabel('Number of Trees (n_estimators)')
axes[0].set_ylabel('Test Accuracy')
axes[0].set_title('Accuracy vs Number of Trees')
axes[0].axvline(tree_counts[elbow_idx], color='red', linestyle='--',
                label=f'Elbow at {tree_counts[elbow_idx]}')
axes[0].legend()

# Right: accuracy vs training time with labels
axes[1].scatter(times, accs, color='crimson', s=60, zorder=5)
for i, n_t in enumerate(tree_counts):
    axes[1].annotate(f"n={n_t}", (times[i], accs[i]),
                     textcoords="offset points", xytext=(8, 5), fontsize=8)
axes[1].set_xlabel('Training Time (seconds)')
axes[1].set_ylabel('Test Accuracy')
axes[1].set_title('Accuracy vs Training Time (sweet spot = top-left)')

plt.tight_layout()
plt.savefig('lesson2_2_tune_forest.png')
plt.show()
print("Plot saved to lesson2_2_tune_forest.png")

print(f"\nSweet spot: n_estimators={tree_counts[elbow_idx]} "
      f"gives {accs[elbow_idx]:.3f} accuracy "
      f"in {times[elbow_idx]:.2f}s")

print("\n--- Exercise 4 complete. Lesson 2.2 workshop done! ---")
