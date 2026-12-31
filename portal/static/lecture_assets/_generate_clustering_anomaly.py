"""
Generate visuals for the four Clustering & Anomaly Detection lectures (Stage 2.3).
    python portal/static/lecture_assets/_generate_clustering_anomaly.py

Reproduces the synthetic network traffic dataset of the lesson (3 000
samples, 6 features: four normal behaviours and 90 rare attacks) and runs
the same K-Means / scoring pipeline the four solution_*.py files do.

The numbers are worked out once; then every picture is drawn for the light
look ("x.png") and for the dark look ("x.dark.png"), see _look.py.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, silhouette_samples

from _look import each_look, save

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

NORMAL_CLASSES = ['web', 'dns', 'remote_admin', 'file_transfer']
ATTACK_CLASSES = ['port_scan', 'exfil', 'DoS']
CLASS_ORDER    = NORMAL_CLASSES + ATTACK_CLASSES
ATTACK_MARKER  = {'port_scan': '^', 'exfil': 's', 'DoS': 'o'}   # attacks share one colour

# Each cluster gets the colour of the class it mostly holds
CLUSTER_DOMINANT = [pd.Series(true_classes[cluster_labels == c]).mode()[0] for c in range(4)]


def on(P, fill):
    """The text colour that reads best on a filled area: dark or light ink."""
    lum = lambda c: sum(w * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
                        for w, v in zip((0.2126, 0.7152, 0.0722), to_rgb(c)))
    ratio = lambda a, b: (max(lum(a), lum(b)) + 0.05) / (min(lum(a), lum(b)) + 0.05)
    return max((P.text, P.card), key=lambda ink: ratio(ink, fill))


def class_colour(P, cls):
    """Normal behaviours take the four series colours, every attack the colour for bad."""
    return P.bad if cls in ATTACK_CLASSES else P.series[NORMAL_CLASSES.index(cls)]


# ── Numbers used by several pictures ─────────────────────────────────────────
# A 2-D toy set and four K-Means steps on it, from deliberately bad centroids
toy_rng = np.random.default_rng(7)
toy = np.vstack([toy_rng.normal(loc=[cx, cy], scale=1.1, size=(60, 2))
                 for cx, cy in [(-3, -3), (3, -3), (-3, 3), (3, 3)]])


def kmeans_step(points, centroids):
    d = np.linalg.norm(points[:, None, :] - centroids[None, :, :], axis=2)
    labels = d.argmin(axis=1)
    new_centroids = np.array([points[labels == k].mean(axis=0)
                              if (labels == k).any() else centroids[k]
                              for k in range(len(centroids))])
    return labels, new_centroids


toy_steps = []
centroids = np.array([[-4, 0], [4, 0], [0, -4], [0, 4]], dtype=float)
for _ in range(4):
    labels, new_centroids = kmeans_step(toy, centroids)
    toy_steps.append((labels, centroids))
    centroids = new_centroids

# Rows = clusters, columns = true classes
purity_grid = np.array([[np.sum((cluster_labels == c) & (true_classes == cls)) for cls in CLASS_ORDER]
                        for c in range(4)])
purity = purity_grid.max(axis=1) / purity_grid.sum(axis=1)

# Elbow and silhouette curves
ks = list(range(2, 11))
inertias, sils = [], []
for k in ks:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sils.append(silhouette_score(X_scaled, labels, sample_size=1000, random_state=42))

# Silhouette of 500 connections
sample_idx = np.random.choice(len(X_scaled), 500, replace=False)
labels4 = cluster_labels[sample_idx]
sil_vals = silhouette_samples(X_scaled[sample_idx], labels4)
mean_sil = sil_vals.mean()

# Anomaly scores, the 95th percentile threshold and the sweep over thresholds
anomaly_scores = km4.transform(X_scaled).min(axis=1)
threshold = np.percentile(anomaly_scores, 95)
flagged = anomaly_scores > threshold
is_attack = true_labels != 0
tp = int((flagged & is_attack).sum())
fp = int((flagged & ~is_attack).sum())
recall = tp / int(is_attack.sum())
precision = tp / int(flagged.sum())

percentiles = np.arange(80, 99.5, 0.5)
pr, rc = [], []
for p in percentiles:
    f = anomaly_scores > np.percentile(anomaly_scores, p)
    pr.append((f & is_attack).sum() / f.sum() if f.sum() else np.nan)
    rc.append((f & is_attack).sum() / is_attack.sum())


def map_axes(ax):
    """A scatter map: the position counts, not the numbers on the axes."""
    ax.set_xticks([]); ax.set_yticks([])
    ax.grid(False)


def centroid_marks(ax, P, points, size=200, **kwargs):
    ax.scatter(points[:, 0], points[:, 1], marker='X', s=size, color=P.text,
               edgecolor=P.card, linewidth=1.6, zorder=10, **kwargs)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 1 — Unsupervised Framing
# ═════════════════════════════════════════════════════════════════════════════

def viz_no_labels(P):
    """What an analyst actually sees: a cloud in one colour."""
    fig, ax = plt.subplots(figsize=(6.6, 4.7))
    ax.scatter(X_2d[:, 0], X_2d[:, 1], s=10, color=P.dim, alpha=0.5, edgecolor='none')
    ax.set_xlabel('PC1'); ax.set_ylabel('PC2')
    ax.text(0.98, 0.97, "No colours.\nNo classes.\nJust shape.", transform=ax.transAxes,
            va='top', ha='right', fontsize=12, linespacing=1.4)
    map_axes(ax)
    save(fig, "cluster_no_labels", P)


def viz_truth_revealed(P):
    """The same map with the real classes."""
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    handles = []
    for cls in CLASS_ORDER:
        mask = true_classes == cls
        attack = cls in ATTACK_CLASSES      # few rows: draw them larger
        marker, colour = ATTACK_MARKER.get(cls, 'o'), class_colour(P, cls)
        ax.scatter(X_2d[mask, 0], X_2d[mask, 1], marker=marker,
                   s=40 if attack else 11, alpha=1 if attack else 0.6, color=colour,
                   edgecolor=P.text if attack else 'none', linewidth=0.8,
                   zorder=5 if attack else 2)
        handles.append(Line2D([], [], marker=marker, linestyle='', color=colour,
                              markersize=8, markeredgecolor=P.text if attack else 'none',
                              label=f'{cls} ({mask.sum()})'))
    ax.set_xlabel('PC1'); ax.set_ylabel('PC2')
    map_axes(ax)
    for title, group, y in (('Normal behaviours', handles[:4], 1.0), ('Attacks', handles[4:], 0.30)):
        legend = ax.legend(handles=group, title=title, loc='upper left', bbox_to_anchor=(0.62, y),
                           handletextpad=0.3, alignment='left')
        legend.get_title().set_fontweight('bold')
        if group[0] is handles[0]:
            ax.add_artist(legend)       # the next legend would replace it
    save(fig, "cluster_truth_revealed", P)


def viz_attack_signatures(P):
    """One strip per attack: the attack against the normal behaviour it starts
    from, on the feature that gives it away."""
    fig, axes = plt.subplots(3, 1, figsize=(6.6, 6.9))
    sig_features = [
        ('port_scan', 'web',           'unique_dest_ports', 'unique_dest_ports',           1),
        ('exfil',     'file_transfer', 'bytes_sent',        'bytes_sent (in thousands)',   1000),
        ('DoS',       'dns',           'connection_rate',   'connection_rate',             1),
    ]
    jitter = np.random.default_rng(5)
    for ax, (cls, base, feat, label, unit) in zip(axes, sig_features):
        for y, c in ((1, base), (0, cls)):
            vals = df.loc[true_classes == c, feat] / unit
            dx = jitter.uniform(-0.2, 0.2, len(vals)) if feat == 'unique_dest_ports' else 0
            attack = (c == cls)
            ax.scatter(vals + dx, y + jitter.uniform(-0.26, 0.26, len(vals)),
                       marker=ATTACK_MARKER.get(c, 'o'),
                       s=38 if attack else 9, alpha=1 if attack else 0.45,
                       color=class_colour(P, c) if attack else P.dim,
                       edgecolor=P.text if attack else 'none', linewidth=0.7)
        edge = df.loc[true_classes == base, feat].max() / unit
        ax.axvline(edge, color=P.text, linestyle='--', lw=1.4)
        above = int((df.loc[true_classes == cls, feat] / unit > edge).sum())
        ax.set_yticks([0, 1])
        ax.set_yticklabels([cls, base])
        ax.set_ylim(-0.5, 1.5)
        ax.grid(False)
        ax.set_xlabel(label)
        ax.set_title(f'{cls}: {above} of 30 above the highest {base} value (dashed)',
                     fontsize=11, loc='left')
    fig.tight_layout(h_pad=1.2)
    save(fig, "cluster_attack_signatures", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 2 — K-Means and Visualisation
# ═════════════════════════════════════════════════════════════════════════════

def viz_kmeans_iterations(P):
    """K-Means settling on a 2-D toy set."""
    fig, axes = plt.subplots(2, 2, figsize=(6.6, 5.6), sharex=True, sharey=True)
    for it, (ax, (labels, centres)) in enumerate(zip(axes.flat, toy_steps)):
        for k in range(4):
            m = labels == k
            ax.scatter(toy[m, 0], toy[m, 1], s=22, color=P.series[k], alpha=0.8, edgecolor='none')
        centroid_marks(ax, P, centres)
        ax.set_title(f'Iteration {it}', pad=6)
        map_axes(ax)
    fig.tight_layout()
    save(fig, "cluster_kmeans_iterations", P)


def viz_kmeans_pca(P):
    """The lab clusters on the PCA map, in the colours of cluster_truth_revealed."""
    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    for c in range(4):
        mask = cluster_labels == c
        ax.scatter(X_2d[mask, 0], X_2d[mask, 1], s=12, alpha=0.6, edgecolor='none',
                   color=class_colour(P, CLUSTER_DOMINANT[c]), label=f'Cluster {c} ({mask.sum()})')
    centroid_marks(ax, P, centroids_2d, 220, label='Centroid')
    ax.set_xlabel('PC1'); ax.set_ylabel('PC2')
    map_axes(ax)
    legend = ax.legend(loc='upper right', handletextpad=0.3)
    for handle in legend.legend_handles[:4]:
        handle.set_sizes([60]); handle.set_alpha(1)
    legend.legend_handles[4].set_sizes([110])
    save(fig, "cluster_kmeans_pca", P)


def viz_purity_grid(P):
    """Heat map: one row per cluster, one column per true class."""
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    cmap = P.cmap()
    ax.imshow(purity_grid, cmap=cmap, aspect='auto')
    ax.set_xticks(range(len(CLASS_ORDER)))
    ax.set_xticklabels(CLASS_ORDER, rotation=28, ha='right', rotation_mode='anchor')
    ax.set_yticks(range(4))
    ax.set_yticklabels([f'C{c}: {CLUSTER_DOMINANT[c]}\n{purity[c]:.1%} pure' for c in range(4)])
    ax.axvline(3.5, color=P.bad, lw=2.4)      # normal behaviours left, attacks right
    ax.text(1.5, -0.62, 'normal behaviours', ha='center', va='bottom', fontsize=11, fontweight='bold')
    ax.text(5, -0.62, 'attacks', ha='center', va='bottom', fontsize=11, fontweight='bold', color=P.bad)
    ax.set_xlabel('True class')
    ax.grid(False)
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    for i in range(4):
        for j in range(len(CLASS_ORDER)):
            v = purity_grid[i, j]
            ax.text(j, i, str(v), ha='center', va='center', fontsize=12, fontweight='bold',
                    color=on(P, cmap(v / purity_grid.max())[:3]))
    save(fig, "cluster_purity_grid", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 3 — Choosing K
# ═════════════════════════════════════════════════════════════════════════════

def viz_elbow_curve(P):
    """Inertia against K, with the elbow at 4."""
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.plot(ks, inertias, '-o', color=P.c1, lw=2.4, markersize=8)
    ax.axvline(4, color=P.good, linestyle='--', lw=2, zorder=1.5)
    ax.text(4.15, 12600, 'Elbow at K=4', color=P.good, fontsize=11.5, fontweight='bold')
    ax.set_xlabel('K (number of clusters)')
    ax.set_ylabel('Inertia')
    ax.set_ylim(3000, 14000)
    ax.set_xticks(ks)
    for k, v in zip(ks, inertias):
        if k <= 5:
            ax.annotate(f'{v:.0f}', (k, v), textcoords="offset points", xytext=(9, 6), fontsize=10.5)
    save(fig, "cluster_elbow_curve", P)


def viz_silhouette_curve(P):
    """Silhouette score against K, with the peak at 4."""
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.plot(ks, sils, '-s', color=P.c1, lw=2.4, markersize=8)
    peak = int(np.argmax(sils))
    ax.scatter([ks[peak]], [sils[peak]], s=260, facecolor='none', edgecolor=P.good, linewidth=2.5, zorder=5)
    ax.annotate(f'Peak at K={ks[peak]} ({sils[peak]:.3f})', (ks[peak], sils[peak]),
                textcoords='offset points', xytext=(0, 15), ha='center',
                color=P.good, fontsize=11.5, fontweight='bold')
    ax.set_ylim(0.28, 0.50)
    ax.set_xlabel('K (number of clusters)')
    ax.set_ylabel('Silhouette score (higher is better)')
    ax.set_xticks(ks)
    save(fig, "cluster_silhouette_curve", P)


def viz_silhouette_diagram(P):
    """One bar per connection, sorted inside each cluster."""
    fig, ax = plt.subplots(figsize=(6.6, 4.8))
    y_lower = 0
    for c in range(4):
        cluster_sil = np.sort(sil_vals[labels4 == c])
        y_upper = y_lower + len(cluster_sil)
        colour = class_colour(P, CLUSTER_DOMINANT[c])
        ax.fill_betweenx(np.arange(y_lower, y_upper), 0, cluster_sil, step='mid',
                         color=colour, linewidth=0)
        ax.text(0.012, (y_lower + y_upper) / 2, f'C{c}: {CLUSTER_DOMINANT[c]}', fontsize=11,
                va='center', ha='left', color=on(P, colour), fontweight='bold')
        y_lower = y_upper + 8
    ax.axvline(mean_sil, color=P.text, linestyle='--', lw=1.8)
    ax.text(mean_sil, y_lower + 2, f'mean = {mean_sil:.2f}', ha='center', va='bottom',
            fontsize=11, fontweight='bold')
    ax.set_ylim(-6, y_lower)
    ax.set_xlabel('Silhouette coefficient')
    ax.set_ylabel('Connections, sorted in each cluster')
    ax.set_yticks([])
    save(fig, "cluster_silhouette_diagram", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 4 — Anomaly Scoring
# ═════════════════════════════════════════════════════════════════════════════

def viz_distance_concept(P):
    """The score is the distance to the nearest centroid."""
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    rng = np.random.default_rng(11)
    a = rng.normal(loc=[2, 2], scale=0.6, size=(50, 2))
    b = rng.normal(loc=[-2, -1], scale=0.7, size=(45, 2))
    ax.scatter(a[:, 0], a[:, 1], s=22, color=P.c1, alpha=0.65, edgecolor='none')
    ax.scatter(b[:, 0], b[:, 1], s=22, color=P.c2, alpha=0.75, edgecolor='none')
    centre_a, centre_b = np.array([2.0, 2.0]), np.array([-2.0, -1.0])
    centroid_marks(ax, P, np.array([centre_a, centre_b]), 170)
    ax.text(2.0, 0.35, 'centroid A', fontsize=11, ha='center', va='top')
    ax.text(-2.0, -2.75, 'centroid B', fontsize=11, ha='center', va='top')

    normal_pt = np.array([1.6, 2.4])
    ax.plot(*zip(normal_pt, centre_a), color=P.good, lw=3, zorder=7)
    ax.scatter(*normal_pt, s=62, color=P.good, edgecolor=P.text, lw=1.2, zorder=11)
    ax.text(1.2, 3.55, 'normal: short distance', fontsize=11, color=P.good, fontweight='bold', ha='center')

    anomaly_pt = np.array([4.5, -2.0])
    ax.plot(*zip(anomaly_pt, centre_a), color=P.bad, lw=2.2, linestyle='--', zorder=7)
    ax.scatter(*anomaly_pt, s=260, color=P.bad, edgecolor=P.text, lw=1.2, zorder=11, marker='*')
    ax.text(4.5, -2.5, 'anomaly: far from\nevery centroid', fontsize=11, color=P.bad,
            fontweight='bold', ha='center', va='top')
    ax.set_xlim(-4.4, 6.6)
    ax.set_ylim(-3.8, 4.1)
    map_axes(ax)
    save(fig, "cluster_distance_concept", P)


def viz_anomaly_histogram(P):
    """The score distribution of the lab with the threshold."""
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    ax.hist(anomaly_scores[~flagged], bins=60, color=P.c1, edgecolor='none')
    ax.hist(anomaly_scores[flagged], bins=20, color=P.bad, edgecolor='none')
    ax.axvline(threshold, color=P.text, linestyle='--', lw=1.8)
    ax.text(threshold + 0.12, 0.985, f'95th percentile = {threshold:.2f}', transform=ax.get_xaxis_transform(),
            va='top', fontsize=11, fontweight='bold')
    ax.text(threshold + 0.12, 0.87,
            f'flagged: {flagged.sum()} of {len(flagged)} connections', color=P.bad, fontweight='bold',
            transform=ax.get_xaxis_transform(), va='top', fontsize=11)
    ax.text(threshold + 0.12, 0.76,
            f'{tp} true positives\n{fp} false alarms\nprecision {precision:.1%}\nrecall {recall:.1%}',
            transform=ax.get_xaxis_transform(), va='top', fontsize=11, linespacing=1.5)
    ax.set_xlabel('Anomaly score (distance to nearest centroid)')
    ax.set_ylabel('Connections')
    ax.grid(False)
    save(fig, "cluster_anomaly_histogram", P)


def viz_pr_recall_tradeoff(P):
    """Precision and recall for every threshold."""
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.plot(percentiles, pr, '-o', color=P.c1, markersize=5, label='Precision')
    ax.plot(percentiles, rc, '-s', color=P.c2, markersize=5, label='Recall')
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2)
    ax.axvline(95, color=P.text, linestyle='--', lw=1.6, zorder=1.5)
    ax.text(94.75, 0.03, 'default threshold\n(95th percentile)', ha='right', va='bottom', fontsize=10.5)
    ax.set_xlabel('Threshold percentile of the anomaly score')
    ax.set_ylabel('Score')
    ax.set_ylim(0, 1.05)
    save(fig, "cluster_pr_recall_tradeoff", P)


if __name__ == "__main__":
    pictures = [viz_no_labels, viz_truth_revealed, viz_attack_signatures,
                viz_kmeans_iterations, viz_kmeans_pca, viz_purity_grid,
                viz_elbow_curve, viz_silhouette_curve, viz_silhouette_diagram,
                viz_distance_concept, viz_anomaly_histogram, viz_pr_recall_tradeoff]
    for P in each_look():
        for picture in pictures:
            picture(P)
        print(f"  {len(pictures)} clustering / anomaly pictures written for the {P.look} look")
    print(purity_grid, purity.round(3), np.round(inertias), np.round(sils, 3), round(mean_sil, 3), sep="\n")
    print(f"threshold {threshold:.2f}  tp {tp}  fp {fp}  precision {precision:.3f}  recall {recall:.3f}")
