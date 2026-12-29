# Exercise 2 — K-Means and Visualisation
#
# Goal: Fit K-Means (k=4) on network traffic data, visualise clusters
#       in 2D PCA space, compare cluster assignments to true labels,
#       and measure cluster purity.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# ── Generate network traffic dataset (self-contained) ────────────────────────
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

# ============================================================
# TASK 1 — K-Means clustering (k=4)
# ============================================================
# Scale features (critical for distance-based algorithms) then
# fit K-Means with 4 clusters — one per expected normal behaviour.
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

# ============================================================
# TASK 2 — PCA visualisation of clusters
# ============================================================
# Reduce to 2D with PCA so we can plot the clusters. Mark centroids
# with black 'X' markers.
print("\n" + "=" * 60)
print("TASK 2 — PCA visualisation of clusters")
print("=" * 60)

pca = PCA(n_components=2, random_state=42)
X_2d = pca.fit_transform(X_scaled)
print(f"PCA explained variance: {pca.explained_variance_ratio_}")

# The next picture uses the same colours for web, dns, remote_admin and file_transfer
colours = ['steelblue', 'purple', 'grey', 'brown']
plt.figure(figsize=(9, 7))
for c in range(4):
    mask = cluster_labels == c
    plt.scatter(X_2d[mask, 0], X_2d[mask, 1], alpha=0.2, s=8,
                color=colours[c], label=f'Cluster {c}')

# Project centroids into PCA space and plot them
centroids_2d = pca.transform(kmeans.cluster_centers_)
plt.scatter(centroids_2d[:, 0], centroids_2d[:, 1],
            c='black', marker='X', s=150, zorder=10, label='Centroids')
plt.xlabel('PC1')
plt.ylabel('PC2')
plt.title('K-Means Clusters in PCA Space')
plt.legend()
plt.tight_layout()
plt.savefig('lesson2_3_ex2_clusters.png')
plt.show()
print("Cluster scatter plot saved.")

# ============================================================
# TASK 3 — Reveal true labels for comparison
# ============================================================
# Same 2D PCA view, but coloured by the actual traffic class.
# Compare to TASK 2 to see how well K-Means recovered the groups.
print("\n" + "=" * 60)
print("TASK 3 — Reveal true labels for comparison")
print("=" * 60)

class_colours = {'web': 'steelblue', 'dns': 'purple', 'remote_admin': 'grey',
                 'file_transfer': 'brown', 'port_scan': 'orange', 'exfil': 'green', 'DoS': 'red'}
plt.figure(figsize=(9, 7))
for cls in class_colours:
    mask = true_classes == cls
    attack = cls in ['port_scan', 'exfil', 'DoS']   # few rows: draw them larger
    plt.scatter(X_2d[mask, 0], X_2d[mask, 1],
                alpha=0.8 if attack else 0.2, s=30 if attack else 8,
                color=class_colours[cls], label=cls)
plt.xlabel('PC1')
plt.ylabel('PC2')
plt.title('True Class Labels in PCA Space')
plt.legend()
plt.tight_layout()
plt.savefig('lesson2_3_ex2_true_labels.png')
plt.show()
print("True label scatter plot saved.")

# ============================================================
# TASK 4 (BONUS) — Cluster purity analysis
# ============================================================
# For each cluster, find the dominant true class and compute purity
# (= majority_class_count / cluster_size). High purity means K-Means
# separated the normal behaviours. The rare attacks have no cluster
# of their own: they show up as the few percent that are not pure.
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

print("\n--- Exercise 2 complete. Move to ../3_choosing_k/solution_choosing_k.py ---")
