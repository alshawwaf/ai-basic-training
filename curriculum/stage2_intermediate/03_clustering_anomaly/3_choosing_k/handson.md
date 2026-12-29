# Lab -- Exercise 3: Choosing K

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_choosing_k.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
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
```

---

## Step 4: Elbow Method (Inertia for K=2 to K=10)

For each K in range(2, 11), fit KMeans and record inertia_. Print a table and plot the elbow curve.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Elbow method (inertia vs K)")
print("=" * 60)
k_values = range(2, 11)
inertias = []
print(f"{'K':>4} {'Inertia':>10}")
print("-" * 18)
for k in k_values:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(X_scaled)
    inertias.append(km.inertia_)
    print(f"{k:>4} {km.inertia_:>10.1f}")
plt.figure(figsize=(8, 5))
plt.plot(list(k_values), inertias, 'b-o')
plt.xlabel('K'), plt.ylabel('Inertia'), plt.title('Elbow Method')
plt.grid(True, alpha=0.3), plt.show()
```

Run your file. You should see:

```text
   K    Inertia
------------------
   2    12980.1
   3     8776.3
   4     6773.1
   5     6021.3
   6     5299.5
   7     4764.6
   8     4431.6
   9     4021.4
  10     3714.4
```

K=4 is the elbow: going from 3 to 4 clusters removes about 2,000 of inertia, going from 4 to 5 only about 750. The curve keeps falling slowly after that because real clusters are not tight balls.

---

## Step 5: Silhouette Score for K=2 to K=10

For each K, fit KMeans and compute silhouette_score(X_scaled, labels). Print table. Plot. Identify K with highest score.

```python
print("\n" + "=" * 60)
print("TASK 2 — Silhouette scores")
print("=" * 60)
sil_scores = []
print(f"{'K':>4} {'Silhouette':>12}")
print("-" * 20)
for k in k_values:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    score = silhouette_score(X_scaled, labels, sample_size=1000, random_state=42)
    sil_scores.append(score)
    print(f"{k:>4} {score:>12.4f}")
best_k = list(k_values)[np.argmax(sil_scores)]
print(f"\nHighest silhouette score at K={best_k}: {max(sil_scores):.4f}")
plt.figure(figsize=(8, 5))
plt.plot(list(k_values), sil_scores, 'r-s')
plt.xlabel('K'), plt.ylabel('Silhouette Score')
plt.title('Silhouette Score vs K')
plt.grid(True, alpha=0.3), plt.show()
```

```text
   K   Silhouette
--------------------
   2       0.3020
   3       0.4214
   4       0.4660
   5       0.4613
   6       0.4152
   7       0.3933
   8       0.3781
   9       0.4034
  10       0.3764

Highest silhouette score at K=4: 0.4660
```

K=4 wins, but K=5 is a close second. The silhouette alone would be a weak argument here. The elbow and the domain knowledge settle it: the fifth cluster is not a new behaviour, it only collects connections with two or more failed connections from the other clusters.

---

## Step 6: Pick K and Justify

Based on both methods, choose K. Print your chosen K and justification.

```python
print("\n" + "=" * 60)
print("TASK 3 — Chosen K and justification")
print("=" * 60)
chosen_k = best_k  # or manually set if you prefer
print(f"Chosen K: {chosen_k}")
print(f"Justification:")
print(f"  Elbow method: clear bend around K=4")
print(f"  Silhouette: highest score at K=4")
print(f"  Domain knowledge: 4 normal behaviours (web, DNS, remote admin, file transfer)")
```

---

## Step 7: TASK 4 (BONUS) — Silhouette Diagram

Create a silhouette diagram for K=4 showing per-cluster silhouette values. (Each cluster is a horizontal band; wider = more samples; further right = higher score.)

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Silhouette diagram for K=4")
print("=" * 60)
print("\n--- Exercise 3 complete. Move to 04_anomaly_scoring.py ---")
from sklearn.metrics import silhouette_samples
sample_idx = np.random.choice(len(X_scaled), 500, replace=False)
X_samp = X_scaled[sample_idx]
km4 = KMeans(n_clusters=4, random_state=42, n_init=10)
labels4 = km4.fit_predict(X_scaled)[sample_idx]
sil_vals = silhouette_samples(X_samp, labels4)

# One horizontal bar per connection, sorted inside each cluster
fig, ax = plt.subplots(figsize=(8, 6))
y_lower = 0
for c in range(4):
    cluster_sil = np.sort(sil_vals[labels4 == c])
    y_upper = y_lower + len(cluster_sil)
    ax.barh(range(y_lower, y_upper), cluster_sil, height=1.0, alpha=0.7)
    ax.text(0.01, (y_lower + y_upper) / 2, f'C{c}', fontsize=9, va='center')
    y_lower = y_upper
ax.axvline(np.mean(sil_vals), color='black', linestyle='--', label='Mean')
ax.set_xlabel('Silhouette Coefficient'), ax.set_ylabel('Samples (grouped by cluster)')
ax.set_title('Silhouette Diagram (K=4, 500-sample subset)')
ax.legend(), plt.tight_layout(), plt.show()
print("Silhouette diagram created (sample of 500 points).")
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_choosing_k.py](solution_choosing_k.py)) if anything looks different. The solution uses the same data and prints the same numbers. The only difference is that it also saves its plots as PNG files, in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. The highest silhouette score is at K=4, 0.4660.

---

## Where next

- **Read the lecture:** [Exercise 3: Choosing K](lecture.md)
- **Solution script:** [solution_choosing_k.py](solution_choosing_k.py)
- **Next exercise:** [Anomaly Scoring](../4_anomaly_scoring/lecture.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
