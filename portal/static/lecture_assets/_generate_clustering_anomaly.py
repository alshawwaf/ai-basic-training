"""
Generate visuals for the four Clustering & Anomaly Detection lectures (Stage 2.3).
    python portal/static/lecture_assets/_generate_clustering_anomaly.py

Reproduces the synthetic network traffic dataset of the lesson (3 000
samples, 6 features: four normal behaviours and 90 rare attacks) and runs
the same K-Means / scoring pipeline the four solution_*.py files do.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, silhouette_samples

OUT = Path(__file__).resolve().parent

DPI  = 140
SAVE = dict(dpi=DPI, bbox_inches="tight", facecolor="white")
ACCENT = "#0891b2"
VIOLET = "#8b5cf6"
RED    = "#dc2626"
ORANGE = "#f59e0b"
GREEN  = "#16a34a"
GREY   = "#64748b"
LIGHT  = "#e2e8f0"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
})

# ── Reproduce the lab dataset (matches every Stage 2.3 solution) ─────────────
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

df = make_full_dataset().reset_index(drop=True)
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES].astype(float).values
true_labels  = df['true_label'].values
true_classes = df['true_class'].values

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 2-D PCA projection used by every cluster scatter plot
pca = PCA(n_components=2, random_state=42)
X_2d = pca.fit_transform(X_scaled)

# K=4 clustering used by lectures 2 & 4
km4 = KMeans(n_clusters=4, random_state=42, n_init=10)
cluster_labels = km4.fit_predict(X_scaled)
centroids_2d = pca.transform(km4.cluster_centers_)

BROWN = "#92400e"
CLASS_COLOURS = {'web': ACCENT, 'dns': VIOLET, 'remote_admin': GREY, 'file_transfer': BROWN,
                 'port_scan': ORANGE, 'exfil': GREEN, 'DoS': RED}
NORMAL_CLASSES = ['web', 'dns', 'remote_admin', 'file_transfer']
ATTACK_CLASSES = ['port_scan', 'exfil', 'DoS']
CLASS_ORDER    = NORMAL_CLASSES + ATTACK_CLASSES

# Each cluster gets the colour of the class it mostly holds
CLUSTER_DOMINANT = [pd.Series(true_classes[cluster_labels == c]).mode()[0] for c in range(4)]
CLUSTER_COLOURS  = [CLASS_COLOURS[cls] for cls in CLUSTER_DOMINANT]


def save(fig, name):
    path = OUT / name
    fig.savefig(path, **SAVE)
    plt.close(fig)
    print(f"  wrote {name}")


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 1 — Unsupervised Framing
# ═════════════════════════════════════════════════════════════════════════════

# 1. cluster_no_labels.png — what an analyst actually sees: a grey blob
fig, ax = plt.subplots(figsize=(7.5, 5.5))
ax.scatter(X_2d[:, 0], X_2d[:, 1], s=10, color=GREY, alpha=0.45, edgecolor='none')
ax.set_xlabel('PC1')
ax.set_ylabel('PC2')
ax.set_title('What the analyst sees: 3 000 connections, no labels')
ax.text(0.02, 0.97, "No colours.\nNo classes.\nJust shape.",
        transform=ax.transAxes, va='top', ha='left',
        fontsize=11, color=GREY,
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=LIGHT))
ax.set_xticks([]); ax.set_yticks([])
save(fig, "cluster_no_labels.png")


# 2. cluster_truth_revealed.png — same plot, real labels exposed
fig, ax = plt.subplots(figsize=(7.5, 5.5))
for cls in CLASS_ORDER:
    mask = true_classes == cls
    attack = cls in ATTACK_CLASSES      # few rows: draw them larger
    ax.scatter(X_2d[mask, 0], X_2d[mask, 1],
               s=42 if attack else 11, alpha=0.95 if attack else 0.35,
               color=CLASS_COLOURS[cls], label=f'{cls} ({mask.sum()})',
               edgecolor='black' if attack else 'none', linewidth=0.6,
               zorder=5 if attack else 2)
ax.set_xlabel('PC1')
ax.set_ylabel('PC2')
ax.set_title('Truth revealed: dense normal behaviours, rare attacks around them')
ax.legend(loc='best', framealpha=0.9)
ax.set_xticks([]); ax.set_yticks([])
save(fig, "cluster_truth_revealed.png")


# 3. cluster_attack_signatures.png — one panel per attack: the attack against the
#    normal behaviour it starts from, on the feature that gives it away
fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
sig_features = [
    ('port_scan', 'web',           'unique_dest_ports', 'Unique destination ports', 1),
    ('exfil',     'file_transfer', 'bytes_sent',        'Bytes sent (thousands)',   1000),
    ('DoS',       'dns',           'connection_rate',   'Connection rate',          1),
]
jitter = np.random.default_rng(5)
for ax, (cls, base, feat, label, unit) in zip(axes, sig_features):
    for y, c in ((1, base), (0, cls)):
        vals = df.loc[true_classes == c, feat] / unit
        dx = jitter.uniform(-0.2, 0.2, len(vals)) if feat == 'unique_dest_ports' else 0
        is_attack_row = (c == cls)
        ax.scatter(vals + dx, y + jitter.uniform(-0.26, 0.26, len(vals)),
                   s=34 if is_attack_row else 9, alpha=0.9 if is_attack_row else 0.35,
                   color=CLASS_COLOURS[c] if is_attack_row else GREY,
                   edgecolor='black' if is_attack_row else 'none', linewidth=0.5)
    edge = df.loc[true_classes == base, feat].max() / unit
    ax.axvline(edge, color=GREY, linestyle='--', lw=1.4)
    above = int((df.loc[true_classes == cls, feat] / unit > edge).sum())
    ax.set_yticks([0, 1])
    ax.set_yticklabels([cls, base])
    ax.set_ylim(-0.5, 1.5)
    ax.set_xlabel(label)
    ax.set_title(f'{cls}: {feat}\n{above} of 30 above the highest {base} value (dashed)',
                 fontsize=11, color=CLASS_COLOURS[cls])
fig.suptitle('Each attack drifts away from the normal behaviour it starts from', y=1.0)
fig.tight_layout()
save(fig, "cluster_attack_signatures.png")


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 2 — K-Means and Visualisation
# ═════════════════════════════════════════════════════════════════════════════

# 4. cluster_kmeans_iterations.png — show K-Means converging on a 2-D toy
toy_rng = np.random.default_rng(7)
toy_blobs = []
for cx, cy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
    toy_blobs.append(toy_rng.normal(loc=[cx, cy], scale=1.1, size=(60, 2)))
toy = np.vstack(toy_blobs)

# Fixed initial centroids that are deliberately bad
init_centroids = np.array([[-4, 0], [4, 0], [0, -4], [0, 4]], dtype=float)

def kmeans_step(points, centroids):
    d = np.linalg.norm(points[:, None, :] - centroids[None, :, :], axis=2)
    labels = d.argmin(axis=1)
    new_centroids = np.array([points[labels == k].mean(axis=0)
                              if (labels == k).any() else centroids[k]
                              for k in range(len(centroids))])
    return labels, new_centroids

palette = [ACCENT, ORANGE, GREEN, RED]
centroids = init_centroids.copy()
fig, axes = plt.subplots(1, 4, figsize=(13.5, 3.6), sharex=True, sharey=True)
for it, ax in enumerate(axes):
    labels, new_centroids = kmeans_step(toy, centroids)
    for k in range(4):
        m = labels == k
        ax.scatter(toy[m, 0], toy[m, 1], s=22, color=palette[k], alpha=0.7,
                   edgecolor='none')
    ax.scatter(centroids[:, 0], centroids[:, 1], marker='X', s=220,
               c='black', edgecolor='white', linewidth=1.6, zorder=5)
    ax.set_title(f'Iteration {it}')
    ax.set_xticks([]); ax.set_yticks([])
    centroids = new_centroids
fig.suptitle('K-Means: assign → recompute → assign → converge', y=1.04)
fig.tight_layout()
save(fig, "cluster_kmeans_iterations.png")


# 5. cluster_kmeans_pca.png — real lab clusters in PCA space with centroids
#    each cluster in the colour of the class it mostly holds, as in cluster_truth_revealed.png
fig, ax = plt.subplots(figsize=(8.5, 6))
for c in range(4):
    mask = cluster_labels == c
    ax.scatter(X_2d[mask, 0], X_2d[mask, 1], s=12, alpha=0.55,
               color=CLUSTER_COLOURS[c], label=f'Cluster {c} ({mask.sum()})', edgecolor='none')
ax.scatter(centroids_2d[:, 0], centroids_2d[:, 1],
           marker='X', s=240, c='black', edgecolor='white',
           linewidth=1.6, zorder=10, label='Centroid')
ax.set_xlabel('PC1')
ax.set_ylabel('PC2')
ax.set_title('K-Means K=4 — clusters in 2-D PCA space')
ax.legend(loc='best', framealpha=0.9)
ax.set_xticks([]); ax.set_yticks([])
save(fig, "cluster_kmeans_pca.png")


# 6. cluster_purity_grid.png — heatmap rows=cluster, cols=true class
purity_grid = np.zeros((4, len(CLASS_ORDER)), dtype=int)
for c in range(4):
    for j, cls in enumerate(CLASS_ORDER):
        purity_grid[c, j] = np.sum((cluster_labels == c) & (true_classes == cls))

purity = purity_grid.max(axis=1) / purity_grid.sum(axis=1)
labelled_rows = [f'C{c}: {CLUSTER_DOMINANT[c]}\n{purity[c]:.1%} pure' for c in range(4)]

fig, ax = plt.subplots(figsize=(10, 5))
im = ax.imshow(purity_grid, cmap='Blues', aspect='auto')
ax.set_xticks(range(len(CLASS_ORDER)))
ax.set_xticklabels(CLASS_ORDER, rotation=20)
ax.axvline(3.5, color=RED, lw=2)      # normal behaviours left, attacks right
ax.set_yticks(range(4))
ax.set_yticklabels(labelled_rows)
ax.set_xlabel('True class (normal behaviours left of the red line, attacks right)')
ax.set_ylabel('K-Means cluster')
ax.set_title('Cluster purity grid — counts of each class per cluster')
for i in range(4):
    for j in range(len(CLASS_ORDER)):
        v = purity_grid[i, j]
        ax.text(j, i, str(v), ha='center', va='center',
                color='white' if v > purity_grid.max() * 0.55 else 'black',
                fontsize=11, fontweight='bold')
fig.colorbar(im, ax=ax, fraction=0.04)
save(fig, "cluster_purity_grid.png")


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 3 — Choosing K
# ═════════════════════════════════════════════════════════════════════════════

# Compute elbow + silhouette curves
ks = list(range(2, 11))
inertias = []
sils = []
for k in ks:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sils.append(silhouette_score(X_scaled, labels, sample_size=1000, random_state=42))

# 7. cluster_elbow_curve.png — inertia vs K with elbow at 4
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(ks, inertias, '-o', color=ACCENT, lw=2.5, markersize=9)
ax.axvline(4, color=ORANGE, linestyle='--', lw=2, label='Elbow at K=4')
ax.set_xlabel('K (number of clusters)')
ax.set_ylabel('Inertia (within-cluster sum of squares)')
ax.set_ylim(3000, 14000)
ax.set_title('Elbow method: inertia drops steeply to K=4, then only slowly')
ax.set_xticks(ks)
ax.legend()
ax.grid(True, alpha=0.3)
# Annotate the actual numbers
for k, v in zip(ks, inertias):
    if k <= 5:
        ax.annotate(f'{v:.0f}', (k, v), textcoords="offset points",
                    xytext=(8, 8), fontsize=9, color=GREY)
save(fig, "cluster_elbow_curve.png")


# 8. cluster_silhouette_curve.png — silhouette score vs K with peak at K=4
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(ks, sils, '-s', color=VIOLET, lw=2.5, markersize=9)
peak = int(np.argmax(sils))
ax.scatter([ks[peak]], [sils[peak]], s=220, facecolor='none',
           edgecolor=ORANGE, linewidth=2.5, zorder=5,
           label=f'Peak at K={ks[peak]} ({sils[peak]:.3f})')
ax.set_xlabel('K (number of clusters)')
ax.set_ylabel('Silhouette score (higher is better)')
ax.set_title('Silhouette score — separation peaks where domain knowledge expects it')
ax.set_xticks(ks)
ax.legend()
ax.grid(True, alpha=0.3)
save(fig, "cluster_silhouette_curve.png")


# 9. cluster_silhouette_diagram.png — per-sample silhouette bars grouped by cluster
sample_idx = np.random.choice(len(X_scaled), 500, replace=False)
X_samp = X_scaled[sample_idx]
labels4 = cluster_labels[sample_idx]
sil_vals = silhouette_samples(X_samp, labels4)
mean_sil = sil_vals.mean()

fig, ax = plt.subplots(figsize=(8.5, 5.5))
y_lower = 0
for c in range(4):
    cluster_sil = np.sort(sil_vals[labels4 == c])
    size_c = len(cluster_sil)
    y_upper = y_lower + size_c
    ax.barh(np.arange(y_lower, y_upper), cluster_sil, height=1.0,
            color=CLUSTER_COLOURS[c], alpha=0.85, edgecolor='none')
    ax.text(0.01, y_lower + size_c / 2, f'C{c}: {CLUSTER_DOMINANT[c]}', fontsize=10,
            va='center', ha='left', color='white', fontweight='bold')
    y_lower = y_upper + 8

ax.axvline(mean_sil, color='black', linestyle='--', lw=1.6,
           label=f'Mean silhouette = {mean_sil:.2f}')
ax.set_xlabel('Silhouette coefficient')
ax.set_ylabel('Samples (sorted within each cluster)')
ax.set_title('Silhouette diagram for K=4 — wide bands, most bars on the right')
ax.set_yticks([])
ax.legend(loc='lower right')
save(fig, "cluster_silhouette_diagram.png")


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 4 — Anomaly Scoring
# ═════════════════════════════════════════════════════════════════════════════

# 10. cluster_distance_concept.png — diagram: point-to-nearest-centroid
fig, ax = plt.subplots(figsize=(8, 5.5))
toy_rng2 = np.random.default_rng(11)
norm_pts  = toy_rng2.normal(loc=[2, 2], scale=0.6, size=(50, 2))
norm_pts2 = toy_rng2.normal(loc=[-2, -1], scale=0.7, size=(45, 2))
ax.scatter(norm_pts[:, 0],  norm_pts[:, 1],  s=22, color=ACCENT, alpha=0.6, edgecolor='none')
ax.scatter(norm_pts2[:, 0], norm_pts2[:, 1], s=22, color=VIOLET, alpha=0.6, edgecolor='none')

centroid_a = np.array([2.0, 2.0])
centroid_b = np.array([-2.0, -1.0])
ax.scatter(*centroid_a, marker='X', s=320, c='black', edgecolor='white', lw=1.6, zorder=10)
ax.scatter(*centroid_b, marker='X', s=320, c='black', edgecolor='white', lw=1.6, zorder=10)
ax.text(centroid_a[0] + 0.15, centroid_a[1] + 0.15, 'centroid A', fontsize=10)
ax.text(centroid_b[0] + 0.15, centroid_b[1] + 0.15, 'centroid B', fontsize=10)

# A "normal" point with a short arrow to its centroid
normal_pt = np.array([1.6, 2.4])
ax.scatter(*normal_pt, s=90, color=GREEN, edgecolor='black', lw=1.2, zorder=8)
ax.annotate('', xy=centroid_a, xytext=normal_pt,
            arrowprops=dict(arrowstyle='-', color=GREEN, lw=2))
ax.text(1.85, 2.7, 'normal\nshort distance', fontsize=10, color=GREEN)

# An "anomaly" far from both
anomaly_pt = np.array([4.5, -2.0])
ax.scatter(*anomaly_pt, s=140, color=RED, edgecolor='black', lw=1.4, zorder=8, marker='*')
ax.annotate('', xy=centroid_a, xytext=anomaly_pt,
            arrowprops=dict(arrowstyle='-', color=RED, lw=2, linestyle='--'))
ax.text(4.6, -1.6, 'anomaly\nfar from every centroid', fontsize=10, color=RED)

ax.set_xlim(-5, 6.5)
ax.set_ylim(-4, 4.5)
ax.set_xticks([]); ax.set_yticks([])
ax.set_title('Anomaly score = distance to nearest centroid')
save(fig, "cluster_distance_concept.png")


# 11. cluster_anomaly_histogram.png — real lab histogram with threshold + TP/FP
distances = km4.transform(X_scaled)
anomaly_scores = distances.min(axis=1)
threshold = np.percentile(anomaly_scores, 95)
flagged = anomaly_scores > threshold
is_attack = true_labels != 0
tp = int((flagged & is_attack).sum())
fp = int((flagged & ~is_attack).sum())
recall = tp / int(is_attack.sum())
precision = tp / int(flagged.sum())

fig, ax = plt.subplots(figsize=(9, 5.2))
ax.hist(anomaly_scores[~flagged], bins=60, color=ACCENT, alpha=0.75,
        edgecolor='none', label='Below threshold (kept)')
ax.hist(anomaly_scores[flagged], bins=20, color=RED, alpha=0.85,
        edgecolor='none', label='Flagged anomalies (top 5%)')
ax.axvline(threshold, color='black', linestyle='--', lw=1.8,
           label=f'95th percentile = {threshold:.2f}')
ax.set_xlabel('Anomaly score (distance to nearest centroid)')
ax.set_ylabel('Connection count')
ax.set_title('Anomaly score distribution — top 5% gets reviewed')
ax.legend(loc='upper right')
ax.text(0.98, 0.62,
        f'Flagged: {flagged.sum()} / {len(flagged)}\n'
        f'True positives: {tp}\n'
        f'False alarms: {fp}\n'
        f'Precision: {precision:.1%}\n'
        f'Recall: {recall:.1%}',
        transform=ax.transAxes, va='top', ha='right',
        fontsize=10,
        bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=LIGHT))
save(fig, "cluster_anomaly_histogram.png")


# 12. cluster_pr_recall_tradeoff.png — sweep threshold percentile, plot P/R
percentiles = np.arange(80, 99.5, 0.5)
pr, rc = [], []
for p in percentiles:
    t = np.percentile(anomaly_scores, p)
    f = anomaly_scores > t
    if f.sum() == 0:
        pr.append(np.nan); rc.append(0)
    else:
        pr.append((f & is_attack).sum() / f.sum())
        rc.append((f & is_attack).sum() / is_attack.sum())

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(percentiles, pr, '-o', color=ACCENT, label='Precision', markersize=5)
ax.plot(percentiles, rc, '-s', color=ORANGE, label='Recall',    markersize=5)
ax.axvline(95, color='black', linestyle='--', lw=1.4, label='Default threshold (95th pct)')
ax.set_xlabel('Threshold percentile of anomaly score')
ax.set_ylabel('Score')
ax.set_title('Threshold tuning: a stricter threshold gains precision and loses recall')
ax.legend(loc='center left')
ax.grid(True, alpha=0.3)
ax.set_ylim(0, 1.05)
save(fig, "cluster_pr_recall_tradeoff.png")


print("\n12 clustering / anomaly visuals written to portal/static/lecture_assets/")
