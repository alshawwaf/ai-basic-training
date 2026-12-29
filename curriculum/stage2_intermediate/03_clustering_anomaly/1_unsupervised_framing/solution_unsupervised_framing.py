# Exercise 1 — Unsupervised Framing
#
# Goal: Understand why labels are often unavailable in security monitoring,
#       explore the dataset WITHOUT labels, and see why normal traffic
#       naturally clusters while attacks appear as outliers.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ── Generate network traffic dataset (self-contained) ────────────────────────
# Four normal behaviours plus a few attacks. The true labels exist for
# evaluation but are NOT used in clustering.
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
true_labels  = df_full['true_label'].values    # hidden, only for evaluation
true_classes = df_full['true_class'].values

# ============================================================
# TASK 1 — Unlabelled dataset inspection
# ============================================================
# In real security monitoring, you rarely have labels. You just have
# raw connection data and need to find patterns yourself.
print("=" * 60)
print("TASK 1 — Unlabelled dataset inspection")
print("=" * 60)
print(f"Shape: {X.shape}")
print(f"Columns: {list(X.columns)}")
print(f"\nNote: NO label column — this is unsupervised!")
print(f"\nDescriptive stats:")
print(X.describe().round(1).to_string())

# ============================================================
# TASK 2 — Feature distributions
# ============================================================
# Can you spot the attacks in the histograms? (Spoiler: not easily. You see
# several humps, which are the normal behaviours, and thin tails.)
print("\n" + "=" * 60)
print("TASK 2 — Feature distributions (can you spot attacks?)")
print("=" * 60)

fig, axes = plt.subplots(2, 3, figsize=(12, 7))
for ax, col in zip(axes.flat, FEATURES):
    X[col].hist(ax=ax, bins=40, color='steelblue', alpha=0.7)
    ax.set_title(col)
plt.suptitle('Feature Distributions (all traffic, no labels)')
plt.tight_layout()
plt.savefig('lesson2_3_ex1_distributions.png')
plt.show()
print("Distribution plots saved.")
print("Observation: some features show multimodal distributions (e.g., bytes_sent)")
print("suggesting multiple natural groups exist — even without labels.")

# ============================================================
# TASK 3 — Diagnostic scatter (labels revealed)
# ============================================================
# Reveal the true labels to confirm that normal traffic is dense and most
# attacks sit away from it. (In practice you'd only do this if you had
# labelled data for evaluation.)
print("\n" + "=" * 60)
print("TASK 3 — Diagnostic scatter (labels revealed for visualisation only)")
print("=" * 60)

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
plt.tight_layout()
plt.savefig('lesson2_3_unsupervised_framing.png')
plt.show()
print("Diagnostic scatter saved.")

# ============================================================
# TASK 4 (BONUS) — Expected cluster descriptions
# ============================================================
# Normal behaviours should form clusters. Attacks should appear as points
# that drift away from the normal behaviour they started from.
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
# a) DoS: bottom-right, a thin trail to the right of the DNS cluster (rate up to ~130)
# b) Exfil: top-left, just above the file transfer cluster (bytes_sent up to ~230000)
# c) Port scan: scattered from the web cluster down towards the DNS cluster
# d) Normal: four dense clusters. The quietest attacks sit inside them.

print("\n--- Exercise 1 complete. Move to ../2_kmeans_and_visualisation/solution_kmeans_and_visualisation.py ---")
