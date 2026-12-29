# Lab — Exercise 4: Scaling and Validation

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_scaling_and_validation.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
```

---

## Step 3: Build the feature matrix from scratch

Add this data-generation block. It creates the raw dataset and pre-engineers the derived features used in previous exercises.

```python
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
raw_df['bytes_per_second'] = raw_df['bytes_sent'] / raw_df['duration']
raw_df['packet_rate'] = raw_df['packets'] / raw_df['duration']
raw_df['bytes_ratio'] = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)
port_risk_map = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}
raw_df['port_risk_score'] = raw_df['dst_port'].apply(lambda p: port_risk_map.get(p, 3 if p < 1024 else 1))
proto_dummies = pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True).astype(int)
y = (raw_df['action'] == 'BLOCK').astype(int)
```

---

## Step 4: Task 1: Assemble and validate the feature matrix

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Assemble and validate the feature matrix")
print("=" * 60)

X = pd.concat([
    raw_df[['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']],
    proto_dummies
], axis=1)
print(f"Shape: {X.shape}")
print(f"\nDtypes:\n{X.dtypes}")
print(f"\nMissing values: {X.isnull().sum().sum()}")
print(f"\nDescriptive stats:")
print(X.describe().round(2).to_string())
```

Run your file. You should see:

```text
TASK 1 — Assemble and validate the feature matrix

Shape: (2000, 6)

Dtypes:
bytes_per_second    float64
packet_rate         float64
bytes_ratio         float64
port_risk_score       int64
proto_TCP             int64
proto_UDP             int64
dtype: object

Missing values: 0
```

---

## Step 5: Task 2: Scale with StandardScaler (train only)

```python
print("\n" + "=" * 60)
print("TASK 2 — StandardScaler (fit on train only)")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)  # NOTE: transform only!

print("Scaled training data verification:")
print(f"{'Feature':20s} {'Mean':>8} {'Std':>8}")
print("-" * 40)
for i, col in enumerate(X.columns):
    print(f"{col:20s} {X_tr_sc[:, i].mean():>8.3f} {X_tr_sc[:, i].std():>8.3f}")
```

Run your file. You should see all means at 0.000 and all stds at 1.000 (a `-0.000` is a tiny rounding error, not a real offset).

```text
TASK 2 — StandardScaler (fit on train only)

Scaled training data verification:
Feature                  Mean      Std
----------------------------------------
bytes_per_second       -0.000    1.000
packet_rate             0.000    1.000
bytes_ratio            -0.000    1.000
port_risk_score         0.000    1.000
proto_TCP              -0.000    1.000
proto_UDP               0.000    1.000
```

---

## Step 6: Task 3: Compare StandardScaler vs MinMaxScaler with an outlier

```python
print("\n" + "=" * 60)
print("TASK 3 — StandardScaler vs MinMaxScaler")
print("=" * 60)

bps = X_train[['bytes_per_second']].copy()
bps_with_outlier = bps.copy()
bps_with_outlier.iloc[0] = 5_000_000  # extreme artificial outlier
print(f"Largest real value: {bps.iloc[1:].values.max():,.0f}, outlier: 5,000,000")

for name, sc in [("StandardScaler", StandardScaler()),
                 ("MinMaxScaler", MinMaxScaler())]:
    print(f"\n{name}:")
    for label, data in [("no outlier", bps), ("outlier", bps_with_outlier)]:
        scaled = sc.fit_transform(data)
        normal = scaled[1:]  # every row except row 0, which holds the outlier
        print(f" {label:10s} normal rows {normal.min():.3f} to {normal.max():.3f}, "
              f"row 0 at {scaled[0, 0]:.3f}")
print("\nMinMaxScaler compresses all normal values toward 0 because of the outlier.")
```

```text
TASK 3 — StandardScaler vs MinMaxScaler

Largest real value: 89,627, outlier: 5,000,000

StandardScaler:
 no outlier normal rows -0.939 to 15.606, row 0 at 0.300
 outlier    normal rows -0.066 to 0.650, row 0 at 39.950

MinMaxScaler:
 no outlier normal rows 0.000 to 1.000, row 0 at 0.075
 outlier    normal rows 0.000 to 0.018, row 0 at 1.000

MinMaxScaler compresses all normal values toward 0 because of the outlier.
```

The outlier squeezes the normal rows with both scalers. `StandardScaler` puts them between -0.066 and 0.650 and leaves the outlier at 39.950, so it still stands out. `MinMaxScaler` caps the outlier at 1.000 and squeezes the normal rows, which filled 0 to 1 before, into 0.000 to 0.018.

---

## Step 7: Task 4 (BONUS) — sklearn Pipeline

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — sklearn Pipeline")
print("=" * 60)

pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('model', LogisticRegression(max_iter=1000))
])
pipeline.fit(X_train, y_train)
acc = pipeline.score(X_test, y_test)
print(f"Pipeline test accuracy: {acc:.3f}")
print("The pipeline automatically fits scaler on X_train only.")

# What do the engineered features and the scaler add?
raw_cols = ['bytes_sent', 'bytes_received', 'packets', 'duration', 'dst_port']
raw_train, raw_test = raw_df.loc[X_train.index, raw_cols], raw_df.loc[X_test.index, raw_cols]
print(f"\nAlways ALLOW:               {(y_test == 0).mean():.3f}")
print(f"Raw columns, same pipeline: {pipeline.fit(raw_train, y_train).score(raw_test, y_test):.3f}")

print(f"\n{'Engineered features':20s} {'Unscaled':>8} {'Scaled':>8}")
for name, model in [("LogisticRegression", LogisticRegression(max_iter=1000)),
                    ("KNN", KNeighborsClassifier())]:
    unscaled = model.fit(X_train, y_train).score(X_test, y_test)
    scaled = Pipeline([('scaler', StandardScaler()), ('model', model)])
    scaled = scaled.fit(X_train, y_train).score(X_test, y_test)
    print(f"{name:20s} {unscaled:>8.3f} {scaled:>8.3f}")

print("\n--- Exercise 4 complete. Lesson 2.1 workshop done! ---")
print("--- Next: stage2_intermediate/02_random_forests/ ---")
```

```text
TASK 4 (BONUS) — sklearn Pipeline

Pipeline test accuracy: 0.868
The pipeline automatically fits scaler on X_train only.

Always ALLOW:               0.693
Raw columns, same pipeline: 0.760

Engineered features  Unscaled   Scaled
LogisticRegression      0.865    0.868
KNN                     0.677    0.863
```

Read the table against 0.693, the score you get by always answering ALLOW:

- **Engineered features matter.** The same pipeline scores 0.760 on the raw number columns and 0.868 on the engineered ones.
- **Scaling decides the result for KNN.** KNN measures distances. Unscaled, `bytes_per_second` runs into the thousands and drowns the other five columns, so KNN scores 0.677, worse than always answering ALLOW. Scaled, it scores 0.863.
- **Logistic regression hardly moves here** (0.865 against 0.868). It learns one weight per column, so it can make up for different units. Scale it anyway: it helps the solver converge and makes the weights comparable.

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_scaling_and_validation.py](solution_scaling_and_validation.py) to check your work.

The sample outputs printed in this lab come from a real run of the lab code.

The solution uses the same 2,000 connections, the same six columns and the same split. Its shape line reads (2000, 6) and its pipeline scores 0.868 on the test set, like yours. It also prints the training accuracy and the median of the normal rows.

---

## Where next

- **Read the lecture:** [Exercise 4: Scaling and Validation](lecture.md)
- **Solution script:** [solution_scaling_and_validation.py](solution_scaling_and_validation.py)
- **Next lesson:** [Lesson 2.2: Random Forests](../../02_random_forests/README.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
