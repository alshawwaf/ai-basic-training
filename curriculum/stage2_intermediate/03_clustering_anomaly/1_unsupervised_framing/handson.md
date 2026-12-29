# Lab -- Exercise 1: Unsupervised Framing

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_unsupervised_framing.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. Add it after the imports:

```python
np.random.seed(42)
# 4 normal behaviours = 2910 rows (97%), 3 attack types x 30 = 90 rows (3%)
n_web, n_dns, n_admin, n_files, n_attack = 900, 800, 650, 560, 30
def make_full_dataset():
    web = pd.DataFrame({
        'connection_rate': np.random.normal(12, 3, n_web).clip(1, None),
        'bytes_sent': np.random.normal(8000, 2500, n_web).clip(100, None),
        'bytes_received': np.random.normal(40000, 9000, n_web).clip(100, None),
        'unique_dest_ports': np.random.poisson(4, n_web).clip(1, None),
        'duration_seconds': np.random.normal(40, 15, n_web).clip(1, None),
        'failed_connections': np.random.poisson(0.5, n_web),
        'true_label': 0, 'true_class': 'web'})
    dns = pd.DataFrame({
        'connection_rate': np.random.normal(35, 7, n_dns).clip(1, None),
        'bytes_sent': np.random.normal(900, 300, n_dns).clip(40, None),
        'bytes_received': np.random.normal(2000, 700, n_dns).clip(40, None),
        'unique_dest_ports': np.random.poisson(1, n_dns).clip(1, None),
        'duration_seconds': np.random.normal(2, 1, n_dns).clip(0.1, None),
        'failed_connections': np.random.poisson(0.5, n_dns),
        'true_label': 0, 'true_class': 'dns'})
    remote_admin = pd.DataFrame({
        'connection_rate': np.random.normal(4, 1.5, n_admin).clip(1, None),
        'bytes_sent': np.random.normal(12000, 4000, n_admin).clip(100, None),
        'bytes_received': np.random.normal(15000, 5000, n_admin).clip(100, None),
        'unique_dest_ports': np.random.poisson(2, n_admin).clip(1, None),
        'duration_seconds': np.random.normal(260, 60, n_admin).clip(10, None),
        'failed_connections': np.random.poisson(0.7, n_admin),
        'true_label': 0, 'true_class': 'remote_admin'})
    file_transfer = pd.DataFrame({
        'connection_rate': np.random.normal(5, 2, n_files).clip(1, None),
        'bytes_sent': np.random.normal(65000, 14000, n_files).clip(100, None),
        'bytes_received': np.random.normal(6000, 2000, n_files).clip(100, None),
        'unique_dest_ports': np.random.poisson(2, n_files).clip(1, None),
        'duration_seconds': np.random.normal(110, 30, n_files).clip(5, None),
        'failed_connections': np.random.poisson(0.5, n_files),
        'true_label': 0, 'true_class': 'file_transfer'})
    # Each attack starts from a normal behaviour and adds a random push per
    # feature: near 0 it hides in normal traffic, near 1 it is loud.
    def push():
        return np.random.uniform(0, 1, n_attack)
    port_scan = pd.DataFrame({   # starts from web
        'connection_rate': np.random.normal(12, 3, n_attack).clip(1, None) + 15 * push(),
        'bytes_sent': np.random.normal(8000, 2500, n_attack).clip(100, None) * (1 - 0.9 * push()),
        'bytes_received': np.random.normal(40000, 9000, n_attack).clip(100, None) * (1 - 0.9 * push()),
        'unique_dest_ports': np.random.poisson(4 + 10 * push()).clip(1, None),
        'duration_seconds': np.random.normal(40, 15, n_attack).clip(1, None) * (1 - 0.9 * push()),
        'failed_connections': np.random.poisson(0.5 + 3 * push()),
        'true_label': 1, 'true_class': 'port_scan'})
    exfil = pd.DataFrame({       # starts from file_transfer
        'connection_rate': np.random.normal(5, 2, n_attack).clip(1, None),
        'bytes_sent': np.random.normal(65000, 14000, n_attack).clip(100, None) + 160000 * push(),
        'bytes_received': np.random.normal(6000, 2000, n_attack).clip(100, None),
        'unique_dest_ports': np.random.poisson(2, n_attack).clip(1, None),
        'duration_seconds': np.random.normal(110, 30, n_attack).clip(5, None) + 400 * push(),
        'failed_connections': np.random.poisson(0.5, n_attack),
        'true_label': 2, 'true_class': 'exfil'})
    dos = pd.DataFrame({         # starts from dns
        'connection_rate': np.random.normal(35, 7, n_attack).clip(1, None) + 100 * push(),
        'bytes_sent': np.random.normal(900, 300, n_attack).clip(40, None),
        'bytes_received': np.random.normal(2000, 700, n_attack).clip(40, None) * (1 - 0.9 * push()),
        'unique_dest_ports': np.random.poisson(1, n_attack).clip(1, None),
        'duration_seconds': np.random.normal(2, 1, n_attack).clip(0.1, None),
        'failed_connections': np.random.poisson(0.5 + 3 * push()),
        'true_label': 3, 'true_class': 'DoS'})
    return pd.concat([web, dns, remote_admin, file_transfer, port_scan, exfil, dos],
                     ignore_index=True).sample(frac=1, random_state=42)
df_full = make_full_dataset()
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df_full[FEATURES]
true_labels = df_full['true_label'].values
true_classes = df_full['true_class'].values
```

---

## Step 4: Inspect the Unlabelled Dataset

Print X.shape, X.dtypes, X.describe(). Confirm: no label column in X.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Unlabelled dataset inspection")
print("=" * 60)
print(f"Shape: {X.shape}")
print(f"Columns: {list(X.columns)}")
print(f"\nNote: NO label column — this is unsupervised!")
print(f"\nDescriptive stats:")
print(X.describe().round(1).to_string())
```

Run your file. You should see:

```text
Shape: (3000, 6)
Columns: ['connection_rate', 'bytes_sent', 'bytes_received', 'unique_dest_ports', 'duration_seconds', 'failed_connections']

Note: NO label column — this is unsupervised!
```

---

## Step 5: Look at Feature Distributions

Plot histograms of all 6 features (2 rows × 3 cols figure). From looking at these, can you identify separate attack groups by eye? Write a comment with your observation.

```python
print("\n" + "=" * 60)
print("TASK 2 — Feature distributions (can you spot attacks?)")
print("=" * 60)
print("Distribution plots created.")
fig, axes = plt.subplots(2, 3, figsize=(12, 7))
for ax, col in zip(axes.flat, FEATURES):
    X[col].hist(ax=ax, bins=40, color='steelblue', alpha=0.7)
    ax.set_title(col)
plt.suptitle('Feature Distributions (all traffic, no labels)')
plt.tight_layout()
plt.show()
print("Observation: some features show multimodal distributions (e.g., bytes_sent)")
print("suggesting multiple natural groups exist — even without labels.")
```

---

## Step 6: Diagnostic Scatter (Reveal Labels)

Plot connection_rate (x) vs bytes_sent (y). Colour each point by true_classes: four normal behaviours (web, dns, remote_admin, file_transfer) and three attacks (port_scan, exfil, DoS). Add a legend. Use a low alpha for the dense normal traffic and larger points for the rare attacks.

```python
print("\n" + "=" * 60)
print("TASK 3 — Diagnostic scatter (labels revealed for visualisation only)")
print("=" * 60)
print("Diagnostic scatter created.")
colours = {'web': 'steelblue', 'dns': 'purple', 'remote_admin': 'grey',
           'file_transfer': 'brown', 'port_scan': 'orange', 'exfil': 'green', 'DoS': 'red'}
plt.figure(figsize=(9, 6))
for cls in colours:
    mask = true_classes == cls
    attack = cls in ['port_scan', 'exfil', 'DoS']   # few rows: draw them larger
    plt.scatter(X.loc[mask, 'connection_rate'],
                X.loc[mask, 'bytes_sent'],
                alpha=0.8 if attack else 0.2, s=30 if attack else 10,
                label=cls, color=colours[cls])
plt.xlabel('connection_rate')
plt.ylabel('bytes_sent')
plt.title('Diagnostic: True Class Labels Revealed')
plt.legend()
plt.yscale('log')
plt.show()
```

Normal traffic forms dense groups. Most attacks sit outside them, but a few land inside: those are the quiet ones, and no plot or model will find them easily.

---

## Step 7: TASK 4 (BONUS) — Describe Expected Cluster Patterns

Based on the scatter from Task 3, write comments describing: a) Where you expect the DoS points (high rate, low bytes) b) Where you expect the exfil points (low rate, very high bytes). Attacks are only 90 of the 3,000 rows, so expect outliers around the normal clusters, not clusters of their own.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Expected cluster descriptions")
print("=" * 60)
expected = {
    'Web cluster': 'moderate rate (~12), moderate bytes_sent (~8000), large downloads',
    'DNS cluster': 'higher rate (~35), tiny bytes_sent (~900), very short',
    'Remote admin cluster': 'low rate (~4), moderate bytes_sent (~12000), long sessions',
    'File transfer cluster': 'low rate (~5), high bytes_sent (~65000)',
    'DoS outliers': 'same tiny bytes as DNS, but connection_rate far above it',
    'Exfil outliers': 'same low rate as file transfer, but more bytes_sent and longer',
    'Port scan outliers': 'near web, but more ports, more failures and fewer bytes',
}
for name, desc in expected.items():
    print(f" {name:22s}: {desc}")
print("\n--- Exercise 1 complete. Move to 02_kmeans_and_visualisation.py ---")
# a) DoS: bottom-right, a thin trail to the right of the DNS cluster (rate up to ~130)
# b) Exfil: top-left, just above the file transfer cluster (bytes_sent up to ~230000)
# c) Port scan: scattered from the web cluster down towards the DNS cluster
# d) Normal: four dense clusters. The quietest attacks sit inside them.
```

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_unsupervised_framing.py](solution_unsupervised_framing.py) if anything looks different.

The solution uses the same data and prints the same numbers: 3,000 connections with 6 features, of which 2,910 (97%) are normal traffic and 90 (3%) are attacks. The only difference is that it also saves its plots as PNG files, in the folder you run it from.

---

## Where next

- **Read the lecture:** [Exercise 1: Unsupervised Framing](lecture.md)
- **Solution script:** [solution_unsupervised_framing.py](solution_unsupervised_framing.py)
- **Next exercise:** [K-Means and Visualisation](../2_kmeans_and_visualisation/lecture.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
