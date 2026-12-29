# Stage 2 Milestone — Network Intrusion Detector
#
# KDD Cup-style network intrusion detection pipeline.
# Demonstrates the full Stage 2 skillset:
#   - Feature engineering on connection-level data
#   - Random Forest classifier
#   - Cross-validation
#   - Multi-class classification (normal vs attack types)
#   - Threshold tuning for operational use

import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (classification_report, confusion_matrix,
                              ConfusionMatrixDisplay, roc_auc_score)

# A Windows pipe cannot write "─" in its default encoding, so print UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

print("=" * 60)
print("  STAGE 2 MILESTONE: NETWORK INTRUSION DETECTOR")
print("=" * 60)

np.random.seed(2024)

# ── 1. Generate KDD Cup-inspired dataset ──────────────────────────────────────
# Attack types: DoS, Probe (scan), R2L (remote-to-local), Normal
# The classes overlap on purpose. Some normal connections get no answer, some
# users mistype a password, some floods are slow, and an R2L attack is a login
# session that looks almost like a normal one.

def make_connections(n, attack_type='normal'):
    # 1 where the server answered, 0 where it did not
    def answered(share):
        return np.random.binomial(1, share, n)

    base = {
        'normal': dict(
            duration=np.random.exponential(15, n).clip(0, 500),
            src_bytes=np.random.lognormal(6.5, 1.5, n).clip(0, 1e6),
            dst_bytes=np.random.lognormal(7.5, 1.8, n).clip(0, 5e6) * answered(0.9),
            wrong_fragment=np.random.poisson(0.01, n),
            hot=np.random.poisson(1, n),
            num_failed_logins=np.random.poisson(0.1, n),
            logged_in=np.random.binomial(1, 0.7, n),
            num_compromised=np.random.poisson(0.02, n),
            srv_count=np.random.lognormal(2.7, 0.9, n).clip(1, 1000).astype(int),
            serror_rate=np.random.beta(0.5, 6, n),
            same_srv_rate=np.random.beta(6, 2, n),
        ),
        'dos': dict(
            duration=np.random.exponential(2, n).clip(0, 60),
            src_bytes=np.random.lognormal(5.2, 1.0, n).clip(0, 50000),
            dst_bytes=np.random.lognormal(5, 1.2, n).clip(0, 50000) * answered(0.3),
            wrong_fragment=np.random.poisson(0.2, n),
            hot=np.random.poisson(0.2, n),
            num_failed_logins=np.zeros(n).astype(int),
            logged_in=np.random.binomial(1, 0.1, n),
            num_compromised=np.zeros(n).astype(int),
            srv_count=np.random.lognormal(4.6, 0.9, n).clip(1, 1000).astype(int),
            serror_rate=np.random.beta(2.5, 2, n),
            same_srv_rate=np.random.beta(8, 1.5, n),
        ),
        'probe': dict(
            duration=np.random.exponential(1.5, n).clip(0, 60),
            src_bytes=np.random.lognormal(4.5, 1.0, n).clip(0, 50000),
            dst_bytes=np.random.lognormal(4.5, 1.5, n).clip(0, 50000) * answered(0.5),
            wrong_fragment=np.zeros(n).astype(int),
            hot=np.random.poisson(0.2, n),
            num_failed_logins=np.zeros(n).astype(int),
            logged_in=np.random.binomial(1, 0.1, n),
            num_compromised=np.zeros(n).astype(int),
            srv_count=np.random.lognormal(2.2, 0.9, n).clip(1, 1000).astype(int),
            serror_rate=np.random.beta(1.2, 3, n),
            same_srv_rate=np.random.beta(2, 3, n),
        ),
        'r2l': dict(
            duration=np.random.exponential(30, n).clip(0, 1200),
            src_bytes=np.random.lognormal(6.7, 1.3, n).clip(0, 1e6),
            dst_bytes=np.random.lognormal(7.2, 1.6, n).clip(0, 5e6) * answered(0.95),
            wrong_fragment=np.zeros(n).astype(int),
            hot=np.random.poisson(2.5, n),
            num_failed_logins=np.random.poisson(1, n),
            logged_in=np.random.binomial(1, 0.6, n),
            num_compromised=np.random.poisson(0.4, n),
            srv_count=np.random.lognormal(2.2, 0.8, n).clip(1, 1000).astype(int),
            serror_rate=np.random.beta(0.8, 5, n),
            same_srv_rate=np.random.beta(4, 2.5, n),
        ),
    }
    df = pd.DataFrame(base[attack_type])
    df['attack_type'] = attack_type
    return df

sizes = {'normal': 4000, 'dos': 1500, 'probe': 800, 'r2l': 400}
df = pd.concat([make_connections(n, t) for t, n in sizes.items()], ignore_index=True)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

print(f"\n── 1. Dataset ──")
print(df['attack_type'].value_counts())

# ── 2. Feature engineering ────────────────────────────────────────────────────
df['bytes_ratio']        = df['src_bytes'] / (df['dst_bytes'] + 1)
df['bytes_per_second']   = (df['src_bytes'] + df['dst_bytes']) / (df['duration'] + 0.001)
df['is_short_conn']      = (df['duration'] < 1).astype(int)
df['high_srv_count']     = (df['srv_count'] > 100).astype(int)
df['is_binary']          = (df['attack_type'] != 'normal').astype(int)

feature_cols = [
    'duration', 'src_bytes', 'dst_bytes', 'wrong_fragment', 'hot',
    'num_failed_logins', 'logged_in', 'num_compromised',
    'srv_count', 'serror_rate', 'same_srv_rate',
    'bytes_ratio', 'bytes_per_second', 'is_short_conn', 'high_srv_count'
]

# Multi-class labels
le = LabelEncoder()
y_multi = le.fit_transform(df['attack_type'])
y_binary = df['is_binary'].values
X = df[feature_cols].values

# ── 3. Train / test split ──────────────────────────────────────────────────────
X_train, X_test, y_train_m, y_test_m, y_train_b, y_test_b = train_test_split(
    X, y_multi, y_binary, test_size=0.2, random_state=42, stratify=y_multi
)

# ── 4. Train models ────────────────────────────────────────────────────────────
print("\n── 2. Training ──")
rf_binary = RandomForestClassifier(n_estimators=200, oob_score=True, n_jobs=-1, random_state=42)
rf_multi  = RandomForestClassifier(n_estimators=200, oob_score=True, n_jobs=-1, random_state=42)

rf_binary.fit(X_train, y_train_b)
rf_multi.fit(X_train, y_train_m)

print(f"Binary classifier OOB score : {rf_binary.oob_score_:.4f}")
print(f"Multi-class classifier OOB  : {rf_multi.oob_score_:.4f}")

# ── 5. Cross-validation ───────────────────────────────────────────────────────
# On the training rows only: the test set stays unseen until step 6
cv = cross_val_score(rf_binary, X_train, y_train_b, cv=5, scoring='roc_auc', n_jobs=-1)
print(f"\n5-fold CV AUC (binary): {cv.mean():.4f} ± {cv.std():.4f}")

# ── 6. Evaluation ─────────────────────────────────────────────────────────────
print("\n── 3. Binary (Normal vs Attack) ──")
y_pred_b = rf_binary.predict(X_test)
print(classification_report(y_test_b, y_pred_b, target_names=['Normal', 'Attack']))
auc = roc_auc_score(y_test_b, rf_binary.predict_proba(X_test)[:, 1])
print(f"ROC AUC: {auc:.4f}")

print("\n── 4. Multi-class (Attack Type) ──")
y_pred_m = rf_multi.predict(X_test)
print(classification_report(y_test_m, y_pred_m, target_names=le.classes_))
# Read the recall per class, not only the accuracy: the rarest attack is the one
# the model misses most.

# ── 7. Feature importances ─────────────────────────────────────────────────────
imp = pd.Series(rf_binary.feature_importances_, index=feature_cols).sort_values(ascending=False)
print("\n── 5. Top Features ──")
print(imp.head(8).round(4).to_string())

# ── 8. Threshold for operations ───────────────────────────────────────────────
# Question from the SOC: "Catch at least 95% of the attacks. How many false alarms
# does that cost?" The threshold is picked on the out-of-bag scores of the training
# rows, then checked once on the test set.
print("\n── 6. Threshold for Operations ──")
p_oob  = rf_binary.oob_decision_function_[:, 1]
p_test = rf_binary.predict_proba(X_test)[:, 1]
thresholds = np.arange(0.05, 1.0, 0.05)
oob_recall = np.array([(p_oob[y_train_b == 1] >= t).mean() for t in thresholds])
chosen = thresholds[oob_recall >= 0.95].max()

print(f"{'Threshold':>9} | {'Attacks caught':>14} | {'False alarms per 1000 normal':>28}")
for t in (0.5, chosen):
    caught = (p_test[y_test_b == 1] >= t).mean()
    false_alarms = (p_test[y_test_b == 0] >= t).mean() * 1000
    print(f"{t:>9.2f} | {caught:>14.1%} | {false_alarms:>28.0f}")

# ── 9. Plots ───────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Binary confusion matrix
cm_b = confusion_matrix(y_test_b, y_pred_b)
ConfusionMatrixDisplay(cm_b, display_labels=['Normal', 'Attack']).plot(ax=axes[0], cmap='Blues', colorbar=False)
axes[0].set_title(f'Binary Classifier\nAUC={auc:.3f}')

# Multi-class confusion matrix
cm_m = confusion_matrix(y_test_m, y_pred_m)
sns.heatmap(cm_m, annot=True, fmt='d', xticklabels=le.classes_, yticklabels=le.classes_,
            cmap='Blues', ax=axes[1])
axes[1].set_title('Multi-class Confusion Matrix')
axes[1].set_xlabel('Predicted')
axes[1].set_ylabel('Actual')

# Feature importance
imp.head(10).sort_values().plot(kind='barh', ax=axes[2], color='steelblue')
axes[2].set_title('Top 10 Feature Importances')

plt.tight_layout()
plt.savefig('milestone_intrusion.png')
plt.show()
print("\nPlot saved to milestone_intrusion.png")
print("\n" + "=" * 60)
print("  MILESTONE COMPLETE")
print("=" * 60)
