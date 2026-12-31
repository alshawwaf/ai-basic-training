# How Trees Make Decisions

You compute Gini and the gain of a cut by hand, create the traffic data of this lesson, and play decision tree for three connections. Work from top to bottom in one file, `01_how_trees_make_decisions.py`.

## Create the traffic data

Four kinds of traffic, 500 connections each. The averages differ, but the spreads overlap. First benign traffic and port scans:

```python
import numpy as np
import pandas as pd

# Fix the random seed so results are reproducible across runs
np.random.seed(42)
n_per_class = 500

# Simulate benign traffic: moderate rate, normal byte volumes, few ports
benign = pd.DataFrame({
    'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
    'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
    'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per_class),
    'label': 0
})
# Port scan: higher rate, many destination ports, lots of failed connections
port_scan = pd.DataFrame({
    'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
    'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
    'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
    'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
    'failed_connections': np.random.poisson(4, n_per_class),
    'label': 1
})
```

Then data theft (exfil) and floods (DoS):

```python
# Data exfiltration: low rate but huge bytes_sent, long duration
exfil = pd.DataFrame({
    'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
    'failed_connections': np.random.poisson(0.7, n_per_class),
    'label': 2
})
# Denial-of-service: extremely high connection rate, tiny payloads, very short duration
dos = pd.DataFrame({
    'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
    'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
    'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
    'failed_connections': np.random.poisson(3, n_per_class),
    'label': 3
})
```

Now put them together, shuffle, and give about 8% of the rows a random label. These play the part of labelling mistakes:

```python
# Combine all classes and shuffle so the model doesn't see them in order
df = pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
    frac=1, random_state=42
)
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']
```

All four labs of this lesson use this data. Keep the order of the lines: the random numbers depend on it.

## Compute Gini for two groups

The first group holds 40 benign, 30 port_scan, 20 exfil and 10 DoS connections. The second holds only benign ones.

```python
print("=" * 60)
print("TASK 1 — Gini impurity calculations")
print("=" * 60)
# Gini says how mixed a node is (0 = pure, at most 0.75 for 4 classes)
# Formula: 1 - sum(p_i^2) where p_i is the proportion of each class
counts_a = np.array([40, 30, 20, 10])
total_a  = counts_a.sum()
probs_a  = counts_a / total_a
gini_a   = 1 - np.sum(probs_a ** 2)
print(f"Mixed node: Gini = {gini_a:.3f}")
# A pure node (all one class) has Gini = 0 -- the tree stops splitting here
counts_b = np.array([100, 0, 0, 0])
probs_b  = counts_b / counts_b.sum()
gini_b   = 1 - np.sum(probs_b ** 2)
print(f"Pure node:  Gini = {gini_b:.3f}")
```

Run the file. You should see:

```text
Mixed node: Gini = 0.700
Pure node:  Gini = 0.000
```

If you get 0.300 for the first group, you forgot the "1 -" at the start of the formula.

## Compute the gain of one cut

A group of 60 benign and 40 DoS connections is cut at 50 connections per second. One side receives 58 benign and 2 DoS, the other 2 benign and 38 DoS.

```python
print("\n" + "=" * 60)
print("TASK 2 — Information gain for a split")
print("=" * 60)
# Reusable Gini function for any class distribution
def gini(counts):
    counts = np.array(counts)
    p = counts / counts.sum()
    return 1 - np.sum(p**2)

# Information gain = parent Gini minus weighted average of children's Gini
# The tree picks the split that maximises this gain at each node
g_parent = gini([60, 40])
g_left   = gini([58, 2])
g_right  = gini([2, 38])
w_left, w_right = 60/100, 40/100
weighted_avg = w_left * g_left + w_right * g_right
gain = g_parent - weighted_avg
print(f"Parent Gini:         {g_parent:.3f}")
print(f"Left child Gini:     {g_left:.3f}  (weight={w_left:.2f})")
print(f"Right child Gini:    {g_right:.3f}  (weight={w_right:.2f})")
print(f"Weighted child Gini: {weighted_avg:.3f}")
print(f"Information Gain:    {gain:.3f}")
```

```text
Parent Gini:         0.480
Left child Gini:     0.064  (weight=0.60)
Right child Gini:    0.095  (weight=0.40)
Weighted child Gini: 0.077
Information Gain:    0.403
```

The weights matter. A tiny pure side must not count as much as a large mixed one.

## Look at the data

```python
print("\n" + "=" * 60)
print("TASK 3 — Dataset inspection")
print("=" * 60)
# Shape and class balance
print(f"Shape: {df.shape}")
counts = df['label'].value_counts().sort_index()
for label, count in counts.items():
    print(f"  {CLASS_NAMES[label]:10s}: {count} ({count/len(df)*100:.1f}%)")
# Average values per class: which features separate the classes?
print("\nFeature means by class:")
print(df.groupby('label')[FEATURES].mean().round(1).to_string())
```

You get 2,000 rows and 7 columns, with 485 to 515 rows per class. The counts are not exactly 500 because of the random labels. The averages show each attack's signature; these are four of the six columns:

| Class | connection_rate | bytes_sent | unique_dest_ports | failed_connections |
|:--|--:|--:|--:|--:|
| 0 benign | 17.0 | 5115.1 | 4.0 | 1.1 |
| 1 port_scan | 25.8 | 2565.7 | 13.7 | 4.0 |
| 2 exfil | 13.0 | 14145.6 | 3.4 | 0.9 |
| 3 DoS | 85.2 | 1868.3 | 3.4 | 3.1 |

## Bonus: classify by hand

Use three rules with round numbers, not those of the trained tree. More than 100 connections per second is DoS. Otherwise, more than 20 ports is a port scan. Otherwise, more than 100,000 bytes is exfil. The rest is benign. Decide on paper first:

```python
# Three connections to classify by hand
connections = [
    {"name": "A", "connection_rate": 80,  "unique_dest_ports": 25, "bytes_sent": 1000},
    {"name": "B", "connection_rate": 20,  "unique_dest_ports": 3,  "bytes_sent": 200},
    {"name": "C", "connection_rate": 60,  "unique_dest_ports": 5,  "bytes_sent": 150000},
]
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Manual rule-based classification")
print("=" * 60)
```

Then let the code check you:

```python
# Walk the rules from top to bottom: the first question answered yes gives the verdict
for conn in connections:
    if conn["connection_rate"] > 100:
        verdict = "DoS"
    elif conn["unique_dest_ports"] > 20:
        verdict = "port_scan"
    elif conn["bytes_sent"] > 100000:
        verdict = "exfil"
    else:
        verdict = "benign"
    print(f"Connection {conn['name']} (rate={conn['connection_rate']}, "
          f"ports={conn['unique_dest_ports']}, bytes={conn['bytes_sent']}): {verdict}")
```

```text
Connection A (rate=80, ports=25, bytes=1000): port_scan
Connection B (rate=20, ports=3, bytes=200): benign
Connection C (rate=60, ports=5, bytes=150000): exfil
```

The first question answered with yes decides. That is how a tree works too.
