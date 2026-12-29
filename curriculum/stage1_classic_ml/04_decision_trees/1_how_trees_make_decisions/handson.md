# Lab -- Exercise 1: How Trees Make Decisions

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_how_trees_make_decisions.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np   # NumPy: array math
import pandas as pd  # pandas: tabular data
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. The four traffic types overlap, and about 8% of the rows get a random label to act as labelling mistakes. All four labs of this lesson use the same data. Add the code after the imports:

```python
np.random.seed(42)  # reproducible RNG
n_per_class = 500   # 500 samples per attack type
# Benign baseline: moderate connection rate, normal byte volumes, few failed connections
benign = pd.DataFrame({
    'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
    'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
    'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per_class),
    'label': 0
})
# Port scan signature: many destination ports, short sessions, frequent failed connections
port_scan = pd.DataFrame({
    'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
    'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
    'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
    'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
    'failed_connections': np.random.poisson(4, n_per_class),
    'label': 1
})
# Data exfiltration: large bytes_sent, longer sessions, few failed connections (looks "normal" otherwise)
exfil = pd.DataFrame({
    'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
    'failed_connections': np.random.poisson(0.7, n_per_class),
    'label': 2
})
# Denial-of-service flood: very high connection rate, small payloads, short sessions
dos = pd.DataFrame({
    'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
    'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
    'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
    'failed_connections': np.random.poisson(3, n_per_class),
    'label': 3
})
# Concatenate then shuffle so the labels aren't ordered 0,0,0,...,1,1,1...
df = pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
    frac=1, random_state=42
)
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']  # human-readable label names
```

---

## Step 4: Compute Gini Impurity Manually

Scenario A: A node with 40 benign, 30 port_scan, 20 exfil, 10 DoS samples. Scenario B: A pure node with 100% benign. For each, compute Gini = 1 - sum(p_i^2).

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Gini impurity calculations")
print("=" * 60)
counts_a = np.array([40, 30, 20, 10])  # mixed node — 4 classes present
total_a  = counts_a.sum()
probs_a  = counts_a / total_a        # convert counts to probabilities
gini_a   = 1 - np.sum(probs_a ** 2)  # Gini formula: 1 - sum(p_i^2); higher = messier
print(f"Mixed node: Gini = {gini_a:.3f}")

counts_b = np.array([100, 0, 0, 0])  # pure node — only one class present
probs_b  = counts_b / counts_b.sum()
gini_b   = 1 - np.sum(probs_b ** 2)  # pure node → Gini = 0 (the goal of every split)
print(f"Pure node:  Gini = {gini_b:.3f}")
```

Run your file. You should see:

```text
Mixed node: Gini = 0.700
Pure node:  Gini = 0.000
```

---

## Step 5: Compute Information Gain for a Split

Parent: 60 benign, 40 DoS (n=100) Split on connection_rate > 50: Left child (rate <= 50): 58 benign, 2 DoS (n=60). Right child (rate > 50): 2 benign, 38 DoS (n=40).

```python
print("\n" + "=" * 60)
print("TASK 2 — Information gain for a split")
print("=" * 60)
def gini(counts):  # reusable Gini helper
    counts = np.array(counts)
    p = counts / counts.sum()
    return 1 - np.sum(p**2)

g_parent = gini([60, 40])         # parent: 60 benign, 40 DoS
g_left   = gini([58, 2])          # left child after splitting on connection_rate <= 50
g_right  = gini([2, 38])          # right child (rate > 50) — almost all DoS
w_left, w_right = 60/100, 40/100  # weight by how many samples landed in each child
weighted_avg = w_left * g_left + w_right * g_right
gain = g_parent - weighted_avg  # information gain = drop in impurity (the tree picks the highest)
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

---

## Step 6: Inspect the Network Traffic Dataset

Print: shape, class distribution (counts and percentages), feature means by class (use df.groupby('label').mean()).

```python
print("\n" + "=" * 60)
print("TASK 3 — Dataset inspection")
print("=" * 60)
print(f"Shape: {df.shape}")                       # (rows, cols)
counts = df['label'].value_counts().sort_index()  # sort by label number 0..3
for label, count in counts.items():
    # Pretty-print the human-readable class name and percentage
    print(f"  {CLASS_NAMES[label]:10s}: {count} ({count/len(df)*100:.1f}%)")
print("\nFeature means by class:")
# .groupby('label').mean() — one row per class showing the typical feature values
print(df.groupby('label')[FEATURES].mean().round(1).to_string())
```

```text
Shape: (2000, 7)
  benign    : 485 (24.2%)
  port_scan : 491 (24.6%)
  exfil     : 515 (25.8%)
  DoS       : 509 (25.4%)

Feature means by class:
       connection_rate  bytes_sent  bytes_received  unique_dest_ports  duration_seconds  failed_connections
label                                                                                                      
0                 17.0      5115.1          8133.5                4.0              29.3                 1.1
1                 25.8      2565.7          4864.8               13.7              12.6                 4.0
2                 13.0     14145.6          4972.7                3.4              57.7                 0.9
3                 85.2      1868.3          3401.7                3.4               8.2                 3.1
```

The counts are not exactly 500 per class because of the random labels. The class averages differ, but each class also spreads around its average, so single connections of different types can look alike.

---

## Step 7: TASK 4 (BONUS) — Manual Classification

Using these rules (round example numbers, not the trained tree): if connection_rate > 100, DoS. Else if unique_dest_ports > 20, port_scan. Else if bytes_sent > 100000, exfil. Else benign.

```python
# Three test connections with hand-picked feature values
connections = [
    {"name": "A", "connection_rate": 80,  "unique_dest_ports": 25, "bytes_sent": 1000},
    {"name": "B", "connection_rate": 20,  "unique_dest_ports": 3,  "bytes_sent": 200},
    {"name": "C", "connection_rate": 60,  "unique_dest_ports": 5,  "bytes_sent": 150000},
]
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Manual rule-based classification")
print("=" * 60)
for conn in connections:
    if conn["connection_rate"] > 100:
        verdict = "DoS"
    elif conn["unique_dest_ports"] > 20:
        verdict = "port_scan"
    elif conn["bytes_sent"] > 100000:
        verdict = "exfil"
    else:
        verdict = "benign"
    print(f"Connection {conn['name']} (rate={conn['connection_rate']}, ports={conn['unique_dest_ports']}, "
          f"bytes={conn['bytes_sent']}): {verdict}")
```

```text
Connection A (rate=80, ports=25, bytes=1000): port_scan
Connection B (rate=20, ports=3, bytes=200): benign
Connection C (rate=60, ports=5, bytes=150000): exfil
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching [solution_how_trees_make_decisions.py](solution_how_trees_make_decisions.py) file if anything looks different.

---

## Where next

- **Read the lecture:** [Exercise 1: How Trees Make Decisions](lecture.md)
- **Solution script:** [solution_how_trees_make_decisions.py](solution_how_trees_make_decisions.py)
- **Next exercise:** [Train and Read the Tree](../2_train_and_read_the_tree/lecture.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
