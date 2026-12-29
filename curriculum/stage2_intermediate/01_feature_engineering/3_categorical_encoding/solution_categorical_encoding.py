# Exercise 3 — Categorical Encoding
#
# Goal: Understand LabelEncoder vs OneHotEncoder, see why one-hot encoding
#       is preferred for nominal categories, and learn the dummy variable trap.

import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ── Rebuild the raw log with a binary label (self-contained) ─────────────────
# The same 2,000 connections are used in all four exercises of this lesson
np.random.seed(42)
n = 2000
timestamps = pd.date_range('2024-01-15 08:00', periods=n, freq='45min')
off_hours = (timestamps.hour < 9) | (timestamps.hour > 17) | (timestamps.dayofweek > 4)
# Some connections are hostile, and a larger share of them arrive off hours
hostile = np.random.rand(n) < np.where(off_hours, 0.35, 0.15)

def pick(values, p_normal, p_hostile):
    return np.where(hostile, np.random.choice(values, n, p=p_hostile),
                             np.random.choice(values, n, p=p_normal))

protocols = pick(['TCP', 'UDP', 'ICMP'], [0.88, 0.08, 0.04], [0.25, 0.40, 0.35])
dst_ports = pick([80, 443, 22, 3389, 8080, 53], [0.30, 0.40, 0.05, 0.03, 0.10, 0.12],
                                                [0.10, 0.15, 0.25, 0.25, 0.10, 0.15])
durations = np.random.exponential(2, n).round(2)
# Hostile traffic moves faster and sends more than it receives
bytes_sent = (60 + durations * np.random.lognormal(np.where(hostile, 8.7, 8.0), 0.8)).astype(int)
bytes_received = (bytes_sent * np.random.lognormal(np.where(hostile, -0.4, 0.4), 0.8)).astype(int)
packets = 1 + np.random.poisson(durations * np.random.lognormal(np.where(hostile, 2.8, 2.0), 0.6))
# The firewall blocks hostile traffic and gets 5% of its decisions wrong
actions = np.where(hostile ^ (np.random.rand(n) < 0.05), 'BLOCK', 'ALLOW')

raw_df = pd.DataFrame({
    'bytes_sent': bytes_sent,
    'bytes_received': bytes_received,
    'packets': packets,
    'duration': durations.clip(0.01),
    'protocol': protocols,
    'dst_port': dst_ports,
    'action': actions
})

# Binary label: 1 = the firewall blocked the connection
raw_df['label'] = (raw_df['action'] == 'BLOCK').astype(int)

# ============================================================
# TASK 1 — LabelEncoder on protocol
# ============================================================
# LabelEncoder maps each category to an integer: ICMP=0, TCP=1, UDP=2.
# Problem: this implies an ordering (ICMP < TCP < UDP) that does not exist.
# A linear model treats the integers as a numeric scale — meaningless here.
print("=" * 60)
print("TASK 1 — LabelEncoder on protocol")
print("=" * 60)

le = LabelEncoder()
raw_df['protocol_label'] = le.fit_transform(raw_df['protocol'])

# Show the mapping
print("LabelEncoder mapping:")
for cls, idx in zip(le.classes_, range(len(le.classes_))):
    print(f"  {cls} -> {idx}")

print(f"\nProblem: treats TCP ({le.transform(['TCP'])[0]}) as halfway between "
      f"ICMP ({le.transform(['ICMP'])[0]}) and "
      f"UDP ({le.transform(['UDP'])[0]}) — meaningless!")
print("A logistic regression would learn a coefficient for this number,")
print("implying 'distance' between protocols that does not exist.")

# ============================================================
# TASK 2 — OneHotEncoder on protocol
# ============================================================
# OneHotEncoder creates one binary column per category.
# drop='first' avoids the dummy variable trap (multicollinearity).
print("\n" + "=" * 60)
print("TASK 2 — OneHotEncoder on protocol (drop first)")
print("=" * 60)

ohe = OneHotEncoder(sparse_output=False, drop='first')
protocol_encoded = ohe.fit_transform(raw_df[['protocol']])

# Get the feature names that remain after dropping the first category
ohe_feature_names = ohe.get_feature_names_out(['protocol'])

print(f"Feature names: {list(ohe_feature_names)}")
print(f"Dropped reference category: {ohe.categories_[0][0]}")
print(f"\nOne encoded row per protocol:")
ohe_df = pd.DataFrame(protocol_encoded, columns=ohe_feature_names)
print(ohe_df.drop_duplicates().to_string())

# ============================================================
# TASK 3 — pd.get_dummies comparison
# ============================================================
# pd.get_dummies is a convenient pandas alternative to OneHotEncoder.
# Verify it produces the same result (column order may differ).
print("\n" + "=" * 60)
print("TASK 3 — pd.get_dummies comparison")
print("=" * 60)

dummies = pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True)
print("pd.get_dummies result (one row per protocol):")
print(dummies.drop_duplicates().to_string())

# Compare: get_dummies should produce the same binary matrix as OHE
# (column names differ in prefix, but values should match)
ohe_values = ohe_df.values
dum_values = dummies.values
match = np.allclose(ohe_values, dum_values)
print(f"\nValues match OneHotEncoder: {match}")

# ============================================================
# TASK 4 (BONUS) — Encoding comparison demo
# ============================================================
# Fit a LogisticRegression with LabelEncoded protocol vs OneHotEncoded.
# Show that encoding choice affects model quality.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Encoding comparison demo")
print("=" * 60)

y = raw_df['label']
base_features = ['bytes_sent', 'packets', 'duration']

# LabelEncoded features — protocol as a single integer column
X_label = raw_df[base_features + ['protocol_label']].copy()

# OneHotEncoded features — protocol as binary columns
X_onehot = pd.concat([raw_df[base_features], ohe_df], axis=1)

results = {}
for name, X in [('LabelEncoded', X_label), ('OneHotEncoded', X_onehot)]:
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2,
                                               random_state=42)
    model = LogisticRegression(max_iter=1000)
    model.fit(X_tr, y_tr)
    acc = accuracy_score(y_te, model.predict(X_te))
    results[name] = acc
    print(f"  {name:<20} accuracy: {acc:.3f}")
print(f"  {'Always ALLOW':<20} accuracy: {(y_te == 0).mean():.3f}")

diff = results['OneHotEncoded'] - results['LabelEncoded']
print(f"\n  Difference: {diff:+.3f}  ({'OHE is better' if diff > 0 else 'LabelEncoded is better' if diff < 0 else 'Same'})")
print("\nNote: For tree-based models (Random Forest, Decision Tree) label encoding")
print("works fine because trees split on thresholds, not distances. But for linear")
print("models and neural networks, always use one-hot encoding for nominal features.")

print("\n--- Exercise 3 complete. Move to ../4_scaling_and_validation/solution_scaling_and_validation.py ---")
