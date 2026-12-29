# Exercise 4 — Anomaly Scoring
#
# Goal: Use distance to nearest K-Means centroid as an anomaly score,
#       set a threshold to flag the top 5% most anomalous connections,
#       and evaluate how well this unsupervised approach catches attacks.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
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

# Scale and fit K-Means (k=4) — reusing the chosen K from Exercise 3
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(X_scaled)

# ============================================================
# TASK 1 — Anomaly score distribution
# ============================================================
# kmeans.transform() returns distance to each centroid.
# The anomaly score is the distance to the NEAREST centroid —
# points far from all centroids are the most suspicious.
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

# ============================================================
# TASK 2 — Flag top-5% anomalies
# ============================================================
# Set the threshold at the 95th percentile of anomaly scores.
# Anything above this threshold gets flagged for review.
print("\n" + "=" * 60)
print("TASK 2 — Flag top-5% anomalies")
print("=" * 60)

threshold = np.percentile(anomaly_scores, 95)
flagged   = anomaly_scores > threshold

print(f"Threshold (95th pct): {threshold:.3f}")
print(f"Flagged anomalies: {flagged.sum()} / {len(anomaly_scores)} "
      f"({flagged.mean()*100:.1f}%)")

# ============================================================
# TASK 3 — Verification: flagged anomalies vs true attacks
# ============================================================
# Now we peek at the true labels (which we pretended not to have)
# to measure precision and recall of this unsupervised detector.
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

# ============================================================
# TASK 4 (BONUS) — Anomaly score histogram
# ============================================================
# Visualise the distribution of anomaly scores. The threshold line
# separates unflagged (blue) from flagged (red) connections.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Anomaly score histogram")
print("=" * 60)

fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(anomaly_scores[~flagged], bins=60, color='steelblue', alpha=0.7,
        label='Not flagged')
ax.hist(anomaly_scores[flagged], bins=30, color='red', alpha=0.7,
        label='Flagged anomalies')
ax.axvline(threshold, color='black', linestyle='--',
           label=f'Threshold={threshold:.2f}')
ax.set_xlabel('Anomaly Score (distance to nearest centroid)')
ax.set_ylabel('Count')
ax.set_title('Anomaly Score Distribution')
ax.legend()
plt.tight_layout()
plt.savefig('lesson2_3_ex4_anomaly_hist.png')
plt.show()
print("Anomaly score histogram saved.")

print("\n--- Exercise 4 complete. Lesson 2.3 workshop done! ---")
print("--- Next: stage2_intermediate/04_overfitting_crossval/ ---")
