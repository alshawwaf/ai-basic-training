# Lab — Exercise 3: Categorical Encoding

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_categorical_encoding.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
```

---

## Step 3: Generate the dataset

Add this data-generation block. Do not modify it.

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
y = (raw_df['action'] == 'BLOCK').astype(int)
```

---

## Step 4: Task 1: LabelEncoder

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — LabelEncoder on protocol")
print("=" * 60)

le = LabelEncoder()
labels_encoded = le.fit_transform(raw_df['protocol'])
print("LabelEncoder mapping:")
for cls, code in zip(le.classes_, range(len(le.classes_))):
    print(f" {cls} → {code}")
print(f"\nFirst 10 encoded values: {labels_encoded[:10]}")

# Comment: logistic regression will treat code 2 (UDP) as "2x" more than
# code 1 (TCP), which has no semantic meaning for protocols.
```

Run your file. You should see:

```text
TASK 1 — LabelEncoder on protocol

LabelEncoder mapping:
 ICMP → 0
 TCP → 1
 UDP → 2

First 10 encoded values: [1 1 1 1 1 1 2 1 1 1]
```

---

## Step 5: Task 2: OneHotEncoder

```python
print("\n" + "=" * 60)
print("TASK 2 — OneHotEncoder (drop first category)")
print("=" * 60)

ohe = OneHotEncoder(drop='first', sparse_output=False)
proto_encoded = ohe.fit_transform(raw_df[['protocol']])
feature_names = ohe.get_feature_names_out(['protocol'])
print(f"Feature names: {list(feature_names)}")
print("(First category dropped is the reference = ICMP)")
encoded_df = pd.DataFrame(proto_encoded, columns=feature_names)
encoded_df['original'] = raw_df['protocol'].values
print("\nOne row per protocol:")
print(encoded_df.drop_duplicates().to_string(index=False))
```

```text
TASK 2 — OneHotEncoder (drop first category)

Feature names: ['protocol_TCP', 'protocol_UDP']
(First category dropped is the reference = ICMP)

One row per protocol:
 protocol_TCP  protocol_UDP original
          1.0           0.0      TCP
          0.0           1.0      UDP
          0.0           0.0     ICMP
```

---

## Step 6: Task 3: pd.get_dummies comparison

```python
print("\n" + "=" * 60)
print("TASK 3 — pd.get_dummies comparison")
print("=" * 60)

dummies = pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True)
print("get_dummies result (one row per protocol):")
print(dummies.drop_duplicates().to_string(index=False))

# Check if they match OHE (values should be the same)
ohe_df = pd.DataFrame(proto_encoded.astype(int), columns=['TCP', 'UDP'])
dum_df = dummies.astype(int)
dum_df.columns = ['TCP', 'UDP']
match = ohe_df.equals(dum_df)
print(f"\nget_dummies matches OneHotEncoder: {match}")
```

```text
TASK 3 — pd.get_dummies comparison

get_dummies result (one row per protocol):
 proto_TCP  proto_UDP
      True      False
     False       True
     False      False

get_dummies matches OneHotEncoder: True
```

---

## Step 7: Task 4 (BONUS) — Compare model accuracy

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — LabelEncoded vs OneHotEncoded model accuracy")
print("=" * 60)

base_features = raw_df[['bytes_sent', 'packets', 'duration']].copy()

# Label encoded version
X_label = base_features.copy()
X_label['protocol'] = labels_encoded

# OHE version
X_ohe = pd.concat([base_features, dummies.astype(int)], axis=1)

for name, X in [("LabelEncoded", X_label), ("OneHotEncoded", X_ohe)]:
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    m = LogisticRegression(max_iter=1000).fit(X_tr, y_tr)
    acc = m.score(X_te, y_te)
    print(f"{name:18s} accuracy: {acc:.3f}")
print(f"{'Always ALLOW':18s} accuracy: {(y_te == 0).mean():.3f}")

print("\n--- Exercise 3 complete. Move to 04_scaling_and_validation.py ---")
```

```text
TASK 4 (BONUS) — LabelEncoded vs OneHotEncoded model accuracy

LabelEncoded       accuracy: 0.755
OneHotEncoded      accuracy: 0.807
Always ALLOW       accuracy: 0.693
```

One-hot encoding gains about 5 points here, from 0.755 to 0.807. The firewall blocks mostly ICMP and UDP and lets most TCP through. On the label encoded scale those are codes 0 and 2, with TCP between them at 1, so a single slope cannot say "both ends are risky, the middle is safe". Two separate columns can.

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_categorical_encoding.py](solution_categorical_encoding.py) to check your work.

The solution uses the same 2,000 connections and the same split, so its encodings (ICMP 0, TCP 1, UDP 2, with ICMP dropped) and its bonus scores match yours: 0.755 label encoded and 0.807 one-hot encoded.

The sample outputs printed in this lab come from a real run of the lab code.

---

## Where next

- **Read the lecture:** [Exercise 3: Categorical Encoding](lecture.md)
- **Solution script:** [solution_categorical_encoding.py](solution_categorical_encoding.py)
- **Next exercise:** [Scaling and Validation](../4_scaling_and_validation/lecture.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
