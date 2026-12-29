# Exercise 2 — Train a Random Forest
#
# Goal: Train a RandomForestClassifier on PE file features, compare it
#       to a single tree, read the classification report, and explore
#       predict_proba for false-positive / hard-to-detect analysis.

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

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
# TASK 1 — Train the random forest
# ============================================================
# n_estimators=100 trees, oob_score=True for a free validation estimate,
# n_jobs=-1 uses all CPU cores for parallel training.
print("=" * 60)
print("TASK 1 — Train the random forest")
print("=" * 60)

forest = RandomForestClassifier(
    n_estimators=100, oob_score=True, random_state=42, n_jobs=-1
)
forest.fit(X_train, y_train)

train_acc = accuracy_score(y_train, forest.predict(X_train))
test_acc  = accuracy_score(y_test, forest.predict(X_test))

print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"OOB score:         {forest.oob_score_:.3f}")

# ============================================================
# TASK 2 — Compare single tree vs forest
# ============================================================
# Single unlimited tree overfits (train=1.000); the forest generalises better.
print("\n" + "=" * 60)
print("TASK 2 — Single tree vs forest comparison")
print("=" * 60)

single_tree = DecisionTreeClassifier(max_depth=None, random_state=42)
single_tree.fit(X_train, y_train)

tree_train = accuracy_score(y_train, single_tree.predict(X_train))
tree_test  = accuracy_score(y_test, single_tree.predict(X_test))

print(f"{'Model':<30} {'Train Acc':>10} {'Test Acc':>10} {'OOB':>10}")
print("-" * 62)
print(f"{'Single Tree (no limit)':<30} {tree_train:>10.3f} {tree_test:>10.3f} {'N/A':>10}")
print(f"{'Random Forest (100 trees)':<30} {train_acc:>10.3f} {test_acc:>10.3f} {forest.oob_score_:>10.3f}")

# ============================================================
# TASK 3 — Classification report
# ============================================================
# Focus on recall for the malware class — missing malware is costly.
# precision = "of files flagged as malware, how many really are?"
# recall    = "of actual malware files, how many did we catch?"
print("\n" + "=" * 60)
print("TASK 3 — Classification report (Random Forest)")
print("=" * 60)

y_pred = forest.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['Benign', 'Malware']))

# ============================================================
# TASK 4 (BONUS) — Predict probabilities
# ============================================================
# predict_proba gives P(malware) for each sample. This lets us find:
# - False positives: benign files the model is most confident are malware
# - Hard-to-detect malware: actual malware with lowest P(malware)
print("=" * 60)
print("TASK 4 (BONUS) — Predict probabilities analysis")
print("=" * 60)

proba = forest.predict_proba(X_test)[:, 1]   # P(malware)

# Build a results DataFrame for analysis
results_df = X_test.copy()
results_df['true_label'] = y_test.values
results_df['p_malware']  = proba

# Top 5 false positives: benign files with highest P(malware)
benign_results = results_df[results_df['true_label'] == 0].sort_values('p_malware', ascending=False)
print("Top 5 false positives (benign files the model thinks are malware):")
for i, (_, row) in enumerate(benign_results.head(5).iterrows()):
    print(f"  {i+1}. entropy={row['file_entropy']:.2f}, packer={int(row['has_packer_sig'])}, "
          f"vsize_ratio={row['virtual_size_ratio']:.1f}, P(malware)={row['p_malware']:.3f}")

# Top 5 hard-to-detect malware: actual malware with lowest P(malware)
malware_results = results_df[results_df['true_label'] == 1].sort_values('p_malware', ascending=True)
print("\nTop 5 hardest-to-detect malware (lowest P(malware) among actual malware):")
for i, (_, row) in enumerate(malware_results.head(5).iterrows()):
    print(f"  {i+1}. entropy={row['file_entropy']:.2f}, packer={int(row['has_packer_sig'])}, "
          f"vsize_ratio={row['virtual_size_ratio']:.1f}, P(malware)={row['p_malware']:.3f}")

print("\n--- Exercise 2 complete. Move to ../3_feature_importance/solution_feature_importance.py ---")
