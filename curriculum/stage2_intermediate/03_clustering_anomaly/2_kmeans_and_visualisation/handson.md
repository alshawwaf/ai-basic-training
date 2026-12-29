# Lab -- Exercise 2: K-Means and Visualisation

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_kmeans_and_visualisation.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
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
true_labels  = df_full['true_label'].values
true_classes = df_full['true_class'].values
```

---

## Step 4: Scale and Fit K-Means (k=4)

Scale X with StandardScaler. Fit KMeans(n_clusters=4, random_state=42, n_init=10). Print cluster sizes. Compare to the four normal behaviours in the data: 900 web, 800 DNS, 650 remote admin and 560 file transfer.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — K-Means clustering (k=4)")
print("=" * 60)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(X_scaled)
unique, counts = np.unique(cluster_labels, return_counts=True)
print("Cluster sizes:")
for c, n in zip(unique, counts):
    print(f"  Cluster {c}: {n} samples")
```

Run your file. You should see:

```text
Cluster sizes:
  Cluster 0: 931 samples
  Cluster 1: 832 samples
  Cluster 2: 651 samples
  Cluster 3: 586 samples
```

Each cluster is close to one behaviour, but most are slightly too large. The extra rows are mainly the 90 attacks, which had to join the nearest cluster.

---

## Step 5: PCA to 2D and Plot Clusters

Fit PCA(n_components=2) on X_scaled. Transform to X_2d. Plot scatter coloured by cluster_labels. Mark centroids with 'X'. Print explained variance ratio.

```python
print("\n" + "=" * 60)
print("TASK 2 — PCA visualisation of clusters")
print("=" * 60)
print("Cluster scatter plot created.")
pca = PCA(n_components=2, random_state=42)
X_2d = pca.fit_transform(X_scaled)
print(f"PCA explained variance: {pca.explained_variance_ratio_}")
# The next picture uses the same colours for web, dns, remote_admin and file_transfer
colours = ['steelblue', 'purple', 'grey', 'brown']
plt.figure(figsize=(9, 7))
for c in range(4):
    mask = cluster_labels == c
    plt.scatter(X_2d[mask,0], X_2d[mask,1], alpha=0.2, s=8, color=colours[c], label=f'Cluster {c}')
centroids_2d = pca.transform(kmeans.cluster_centers_)
plt.scatter(centroids_2d[:,0], centroids_2d[:,1], c='black', marker='X', s=150, zorder=10, label='Centroids')
plt.xlabel('PC1'), plt.ylabel('PC2')
plt.title('K-Means Clusters in PCA Space')
plt.legend(), plt.show()
```

---

## Step 6: Reveal True Labels

Plot the same PCA 2D scatter, but colour by true_classes. Compare to Task 2. How well do K-Means clusters align with the normal behaviours, and where do the attacks sit?

```python
print("\n" + "=" * 60)
print("TASK 3 — Reveal true labels for comparison")
print("=" * 60)
print("True label scatter created.")
class_colours = {'web': 'steelblue', 'dns': 'purple', 'remote_admin': 'grey',
                 'file_transfer': 'brown', 'port_scan': 'orange', 'exfil': 'green', 'DoS': 'red'}
plt.figure(figsize=(9, 7))
for cls in class_colours:
    mask = true_classes == cls
    attack = cls in ['port_scan', 'exfil', 'DoS']   # few rows: draw them larger
    plt.scatter(X_2d[mask, 0], X_2d[mask, 1],
                alpha=0.8 if attack else 0.2, s=30 if attack else 8,
                color=class_colours[cls], label=cls)
plt.xlabel('PC1'), plt.ylabel('PC2')
plt.title('True Class Labels in PCA Space')
plt.legend(), plt.show()
```

The four normal behaviours have the same colours as their clusters in the picture before, so orange, green and red show only attacks.

Remote admin and file transfer overlap in this picture because PCA keeps only 2 dimensions (60% of the variance). K-Means uses all 6 features and still separates them.

---

## Step 7: TASK 4 (BONUS) — Cluster Purity

For each cluster (0-3), print how many samples of each true_class it contains. Compute purity = majority_class_count / cluster_size.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Cluster purity analysis")
print("=" * 60)
print(f"{'Cluster':>7} | {'Dominant class':>14} | {'Purity':>7} | {'Size':>5}")
print("-" * 45)
for c in range(4):
    mask = cluster_labels == c
    classes_in_cluster = true_classes[mask]
    dominant = pd.Series(classes_in_cluster).value_counts().idxmax()
    count    = pd.Series(classes_in_cluster).value_counts().max()
    total    = mask.sum()
    purity   = count / total
    print(f"{c:>7} | {dominant:>14} | {purity:>7.1%} | {total:>5}")
```

```text
Cluster | Dominant class |  Purity |  Size
---------------------------------------------
      0 |            web |   96.7% |   931
      1 |            dns |   96.2% |   832
      2 |   remote_admin |   99.5% |   651
      3 |  file_transfer |   94.9% |   586
```

No cluster is dominated by an attack. All 30 exfiltrations are inside the file transfer cluster, all 30 DoS connections are inside the DNS cluster, and 28 of the 30 port scans are inside the web cluster. The cluster label alone will never flag them. Their distance from the centroid can, and that is Exercise 4.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_kmeans_and_visualisation.py](solution_kmeans_and_visualisation.py)) if anything looks different. The solution uses the same data and prints the same numbers. The only difference is that it also saves its plots as PNG files, in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. It gives four clusters of 931, 832, 651 and 586 connections, between 94.9% and 99.5% pure.

---

## Where next

- **Read the lecture:** [Exercise 2: K-Means and Visualisation](lecture.md)
- **Solution script:** [solution_kmeans_and_visualisation.py](solution_kmeans_and_visualisation.py)
- **Next exercise:** [Choosing K](../3_choosing_k/lecture.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
