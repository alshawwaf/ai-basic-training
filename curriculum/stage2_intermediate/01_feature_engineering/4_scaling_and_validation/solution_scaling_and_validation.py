# Exercise 4 — Scaling and Validation
#
# Goal: Assemble a complete feature matrix, scale it properly
#       (fit on train, transform both), compare StandardScaler vs MinMaxScaler,
#       and build a full sklearn Pipeline.

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

# ── Rebuild features from scratch (self-contained) ──────────────────────────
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

# Derive the features built in exercises 2 and 3
raw_df['bytes_per_second'] = np.where(raw_df['duration'] > 0,
                                       raw_df['bytes_sent'] / raw_df['duration'], 0)
raw_df['packet_rate']      = np.where(raw_df['duration'] > 0,
                                       raw_df['packets'] / raw_df['duration'], 0)
raw_df['bytes_ratio']      = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)

# Port risk score
port_risk_map = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}
raw_df['port_risk_score'] = raw_df['dst_port'].apply(
    lambda p: port_risk_map.get(p, 3 if p < 1024 else 1)
)

# One-hot encode protocol (drop first to avoid dummy variable trap)
proto_dummies = pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True).astype(int)

# Binary label: 1 = the firewall blocked the connection
raw_df['label'] = (raw_df['action'] == 'BLOCK').astype(int)

# ============================================================
# TASK 1 — Assemble the full feature matrix
# ============================================================
# Combine all derived features into one DataFrame X.
# Validate: correct shape, all numeric, no NaN.
print("=" * 60)
print("TASK 1 — Assemble the full feature matrix")
print("=" * 60)

feature_cols = ['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']

X = pd.concat([raw_df[feature_cols], proto_dummies], axis=1)
y = raw_df['label']

print(f"Shape: {X.shape}")
print(f"All dtypes:\n{X.dtypes}")
print(f"\nMissing values: {X.isnull().sum().sum()}")
print(f"\nDescriptive statistics:")
print(X.describe().round(2).to_string())

# ============================================================
# TASK 2 — Scale with StandardScaler
# ============================================================
# Critical rule: fit the scaler on training data ONLY, then transform both.
# If you fit on test data too, the test set's distribution leaks into the
# scaling parameters, giving optimistic performance estimates.
print("\n" + "=" * 60)
print("TASK 2 — Scale with StandardScaler (fit on train only)")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)   # learns mean and std from TRAIN
X_test_scaled  = scaler.transform(X_test)          # applies SAME mean/std to TEST

# Verify: training set should have mean~0 and std~1 after scaling
train_means = X_train_scaled.mean(axis=0)
train_stds  = X_train_scaled.std(axis=0)

print("Column means after scaling (should all be ~0.00):")
for col, m in zip(X.columns, train_means):
    print(f"  {col:<20} {m:+.4f}")

print("\nColumn stds after scaling (should all be ~1.00):")
for col, s in zip(X.columns, train_stds):
    print(f"  {col:<20} {s:.4f}")

# ============================================================
# TASK 3 — Compare StandardScaler vs MinMaxScaler
# ============================================================
# StandardScaler uses (x - mean) / std. It has no upper bound, so an extreme
# value stays visible, but the outlier inflates the mean and the std.
# MinMaxScaler uses (x - min) / (max - min). One extreme value takes 1.0
# and compresses all others toward 0.
print("\n" + "=" * 60)
print("TASK 3 — StandardScaler vs MinMaxScaler on bytes_per_second")
print("=" * 60)

bps = X_train[['bytes_per_second']].copy()
bps_with_outlier = bps.copy()
bps_with_outlier.iloc[0] = 5_000_000  # extreme artificial outlier
print(f"Largest real value: {bps.iloc[1:].values.max():,.0f}, outlier: 5,000,000")

for name, sc in [("StandardScaler", StandardScaler()), ("MinMaxScaler", MinMaxScaler())]:
    print(f"\n{name}:")
    for label, data in [("no outlier", bps), ("outlier", bps_with_outlier)]:
        scaled = sc.fit_transform(data)
        normal = scaled[1:]  # every row except row 0, which holds the outlier
        print(f"  {label:<10} normal rows {normal.min():.3f} to {normal.max():.3f}, "
              f"median {np.median(normal):.3f}, row 0 at {scaled[0, 0]:.3f}")

print("\nOne outlier squeezes the normal rows with either scaler. MinMaxScaler also")
print("caps the outlier at 1.0; StandardScaler leaves it far outside the usual range.")
print("When outliers dominate, use RobustScaler or a log transform.")

# ============================================================
# TASK 4 (BONUS) — Full Pipeline
# ============================================================
# sklearn Pipeline chains scaler + model so fit/transform rules
# are enforced automatically. The scaler fits ONLY on training data
# inside the pipeline — no risk of accidental leakage.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Full Pipeline")
print("=" * 60)

pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('model',  LogisticRegression(max_iter=1000)),
])

# fit calls scaler.fit_transform on X_train, then model.fit
pipeline.fit(X_train, y_train)

# score calls scaler.transform on X_test (NOT fit_transform), then model.predict
train_acc = pipeline.score(X_train, y_train)
test_acc  = pipeline.score(X_test, y_test)

print(f"Pipeline training accuracy: {train_acc:.3f}")
print(f"Pipeline test accuracy:     {test_acc:.3f}")
print(f"\nThe pipeline automatically applies fit_transform to train and")
print(f"transform-only to test — no manual scaler management needed.")

# What do the engineered features and the scaler add?
raw_cols = ['bytes_sent', 'bytes_received', 'packets', 'duration', 'dst_port']
raw_train, raw_test = raw_df.loc[X_train.index, raw_cols], raw_df.loc[X_test.index, raw_cols]
print(f"\nAlways ALLOW:               {(y_test == 0).mean():.3f}")
print(f"Raw columns, same pipeline: {pipeline.fit(raw_train, y_train).score(raw_test, y_test):.3f}")

# KNN compares distances, so an unscaled bytes_per_second drowns every other column
print(f"\n{'Engineered features':<20} {'Unscaled':>8} {'Scaled':>8}")
for name, model in [("LogisticRegression", LogisticRegression(max_iter=1000)),
                    ("KNN", KNeighborsClassifier())]:
    unscaled = model.fit(X_train, y_train).score(X_test, y_test)
    scaled = Pipeline([('scaler', StandardScaler()), ('model', model)])
    scaled = scaled.fit(X_train, y_train).score(X_test, y_test)
    print(f"{name:<20} {unscaled:>8.3f} {scaled:>8.3f}")

print("\n--- Exercise 4 complete. Lesson 2.1 workshop done! ---")
