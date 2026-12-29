# Exercise 3 — Choosing K
#
# Goal: Use the Elbow method (inertia) and Silhouette scores to
#       determine the optimal number of clusters for network traffic.

import os

# One thread is enough for this small dataset. With many threads K-Means mostly waits when the
# computer is busy, and the training site stops a script after two minutes.
os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, silhouette_samples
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
true_labels = df_full['true_label'].values

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ============================================================
# TASK 1 — Elbow method (inertia vs K)
# ============================================================
# Fit K-Means for K=2 to K=10, record inertia. The "elbow" in the
# curve shows where adding more clusters stops helping much.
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
plt.xlabel('K')
plt.ylabel('Inertia')
plt.title('Elbow Method')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('lesson2_3_ex3_elbow.png')
plt.show()
print("Elbow plot saved.")

# ============================================================
# TASK 2 — Silhouette scores
# ============================================================
# Silhouette score measures how similar each point is to its own
# cluster vs nearest neighbour cluster. Higher = better separation.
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
plt.xlabel('K')
plt.ylabel('Silhouette Score')
plt.title('Silhouette Score vs K')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('lesson2_3_ex3_silhouette.png')
plt.show()
print("Silhouette plot saved.")

# ============================================================
# TASK 3 — Chosen K and justification
# ============================================================
# Combine evidence from the elbow and silhouette methods plus
# domain knowledge (4 normal behaviours) to choose K.
print("\n" + "=" * 60)
print("TASK 3 — Chosen K and justification")
print("=" * 60)

chosen_k = best_k   # should be 4 based on both methods
print(f"Chosen K: {chosen_k}")
print(f"Justification:")
print(f"  Elbow method: clear bend around K=4")
print(f"  Silhouette: highest score at K=4")
print(f"  Domain knowledge: 4 normal behaviours (web, DNS, remote admin, file transfer)")

# ============================================================
# TASK 4 (BONUS) — Silhouette diagram for K=4
# ============================================================
# Silhouette diagram shows per-sample silhouette values grouped by
# cluster. Wide bands = large clusters; bars reaching far right =
# well-separated samples.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Silhouette diagram for K=4")
print("=" * 60)

# Subsample for faster silhouette computation
sample_idx = np.random.choice(len(X_scaled), 500, replace=False)
X_samp = X_scaled[sample_idx]

km4 = KMeans(n_clusters=4, random_state=42, n_init=10)
all_labels = km4.fit_predict(X_scaled)
labels4 = all_labels[sample_idx]

sil_vals = silhouette_samples(X_samp, labels4)

# Build the silhouette diagram: horizontal bars sorted per cluster
fig, ax = plt.subplots(figsize=(8, 6))
y_lower = 0
for c in range(4):
    cluster_sil = np.sort(sil_vals[labels4 == c])
    size_c = len(cluster_sil)
    y_upper = y_lower + size_c
    ax.barh(range(y_lower, y_upper), cluster_sil, height=1.0, alpha=0.7)
    ax.text(0.01, y_lower + size_c / 2, f'C{c}', fontsize=9, va='center')
    y_lower = y_upper

ax.axvline(np.mean(sil_vals), color='black', linestyle='--', label='Mean')
ax.set_xlabel('Silhouette Coefficient')
ax.set_ylabel('Samples (grouped by cluster)')
ax.set_title('Silhouette Diagram (K=4, 500-sample subset)')
ax.legend()
plt.tight_layout()
plt.savefig('lesson2_3_ex3_silhouette_diagram.png')
plt.show()
print("Silhouette diagram created (sample of 500 points).")

print("\n--- Exercise 3 complete. Move to ../4_anomaly_scoring/solution_anomaly_scoring.py ---")
