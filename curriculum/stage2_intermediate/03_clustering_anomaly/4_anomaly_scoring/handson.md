# Lab -- Exercise 4: Anomaly Scoring

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_anomaly_scoring.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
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
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(X_scaled)
```

---

## Step 4: Compute Anomaly Scores

Use kmeans.transform(X_scaled) to get distances to all centroids. Take np.min(..., axis=1) to get distance to nearest centroid. Print: mean, std, min, max, 95th percentile of anomaly scores.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Anomaly score distribution")
print("=" * 60)
all_distances = kmeans.transform(X_scaled)   # shape (3000, 4)
anomaly_scores = np.min(all_distances, axis=1)
print(f"Mean:       {anomaly_scores.mean():.3f}")
print(f"Std:        {anomaly_scores.std():.3f}")
print(f"Min:        {anomaly_scores.min():.3f}")
print(f"Max:        {anomaly_scores.max():.3f}")
print(f"95th pct:   {np.percentile(anomaly_scores, 95):.3f}")
```

Run your file. You should see:

```text
Mean:       1.294
Std:        0.764
Min:        0.379
Max:        8.752
95th pct:   2.749
```

---

## Step 5: Flag Anomalies at 95th Percentile

Set threshold = 95th percentile of anomaly_scores. Flag samples where anomaly_score > threshold. Print: threshold value, number flagged, percentage flagged.

```python
print("\n" + "=" * 60)
print("TASK 2 — Flag top-5% anomalies")
print("=" * 60)
threshold = np.percentile(anomaly_scores, 95)
flagged   = anomaly_scores > threshold
print(f"Threshold (95th pct): {threshold:.3f}")
print(f"Flagged anomalies: {flagged.sum()} / {len(anomaly_scores)} ({flagged.mean()*100:.1f}%)")
```

```text
Threshold (95th pct): 2.749
Flagged anomalies: 150 / 3000 (5.0%)
```

---

## Step 6: Verify Against True Labels

Of the flagged anomalies, compute: precision = fraction that are true attacks (true_label != 0) recall = fraction of ALL attacks that were flagged

```python
print("\n" + "=" * 60)
print("TASK 3 — Verification: flagged anomalies vs true attacks")
print("=" * 60)
is_attack = true_labels != 0
true_positives = np.sum(flagged & is_attack)
precision = true_positives / flagged.sum()
recall    = true_positives / is_attack.sum()
print(f"Total attacks in dataset: {is_attack.sum()}")
print(f"Flagged anomalies:        {flagged.sum()}")
print(f"True attacks in flagged:  {true_positives}")
print(f"Precision: {precision:.3f}  (of flagged, fraction are real attacks)")
print(f"Recall:    {recall:.3f}  (of all attacks, fraction were flagged)")
print(f"\nNote: missed attacks are the quiet ones that look like normal traffic.")
print(f"False alarms are normal connections at the edge of their cluster.")
```

```text
Total attacks in dataset: 90
Flagged anomalies:        150
True attacks in flagged:  63
Precision: 0.420  (of flagged, fraction are real attacks)
Recall:    0.700  (of all attacks, fraction were flagged)

Note: missed attacks are the quiet ones that look like normal traffic.
False alarms are normal connections at the edge of their cluster.
```

Without seeing a single label, the score finds 63 of the 90 attacks. Only 3% of all connections are attacks, so picking 150 at random would find about 5. Precision cannot go above 0.600 here, because 150 connections are flagged and only 90 attacks exist.

---

## Step 7: TASK 4 (BONUS) — Anomaly Score Distribution Plot

Plot histogram of anomaly_scores. Mark the threshold with a vertical dashed line. Shade the flagged region red, the region below the threshold blue.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Anomaly score histogram")
print("=" * 60)
print("\n--- Exercise 4 complete. Lesson 2.3 workshop done! ---")
print("--- Next: stage2_intermediate/04_overfitting_crossval/ ---")
fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(anomaly_scores[~flagged], bins=60, color='steelblue', alpha=0.7, label='Not flagged')
ax.hist(anomaly_scores[flagged], bins=30, color='red', alpha=0.7, label='Flagged anomalies')
ax.axvline(threshold, color='black', linestyle='--', label=f'Threshold={threshold:.2f}')
ax.set_xlabel('Anomaly Score (distance to nearest centroid)')
ax.set_ylabel('Count')
ax.set_title('Anomaly Score Distribution')
ax.legend()
plt.show()
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_anomaly_scoring.py](solution_anomaly_scoring.py)) if anything looks different. The solution uses the same data and prints the same numbers. The only difference is that it also saves its plots as PNG files, in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. The mean score is 1.294, the threshold 2.749, and 150 connections are flagged, with precision 0.420 and recall 0.700. Read the precision against the base rate: 90 of the 3,000 rows (3%) are attacks, so a flagged connection is 14 times more likely to be an attack than a random one.

---

## Where next

- **Read the lecture:** [Exercise 4: Anomaly Scoring](lecture.md)
- **Solution script:** [solution_anomaly_scoring.py](solution_anomaly_scoring.py)
- **Next lesson:** [Lesson 2.4: Cross-Validation & Overfitting](../../04_overfitting_crossval/README.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
