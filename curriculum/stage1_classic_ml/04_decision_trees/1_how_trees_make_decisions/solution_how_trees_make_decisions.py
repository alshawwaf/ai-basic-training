import numpy as np
import pandas as pd

# Fix the random seed so results are reproducible across runs
np.random.seed(42)
n_per_class = 500

# Simulate benign traffic: moderate rate, normal byte volumes, few ports
benign = pd.DataFrame({
    'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
    'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
    'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per_class),
    'label': 0
})
# Port scan: higher rate, many destination ports, lots of failed connections
port_scan = pd.DataFrame({
    'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
    'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
    'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
    'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
    'failed_connections': np.random.poisson(4, n_per_class),
    'label': 1
})
# Data exfiltration: low rate but huge bytes_sent, long duration
exfil = pd.DataFrame({
    'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
    'failed_connections': np.random.poisson(0.7, n_per_class),
    'label': 2
})
# Denial-of-service: extremely high connection rate, tiny payloads, very short duration
dos = pd.DataFrame({
    'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
    'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
    'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
    'failed_connections': np.random.poisson(3, n_per_class),
    'label': 3
})
# Combine all classes and shuffle so the model doesn't see them in order
df = pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
    frac=1, random_state=42
)
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']

print("=" * 60)
print("TASK 1 — Gini impurity calculations")
print("=" * 60)
# Gini impurity measures how "mixed" a node is (0 = pure, max ~0.75 for 4 classes)
# Formula: 1 - sum(p_i^2) where p_i is the proportion of each class
counts_a = np.array([40, 30, 20, 10])
total_a  = counts_a.sum()
probs_a  = counts_a / total_a
gini_a   = 1 - np.sum(probs_a ** 2)
print(f"Mixed node: Gini = {gini_a:.3f}")
# A pure node (all one class) has Gini = 0 -- the tree stops splitting here
counts_b = np.array([100, 0, 0, 0])
probs_b  = counts_b / counts_b.sum()
gini_b   = 1 - np.sum(probs_b ** 2)
print(f"Pure node:  Gini = {gini_b:.3f}")

print("\n" + "=" * 60)
print("TASK 2 — Information gain for a split")
print("=" * 60)
# Reusable Gini function for any class distribution
def gini(counts):
    counts = np.array(counts)
    p = counts / counts.sum()
    return 1 - np.sum(p**2)

# Information gain = parent Gini minus weighted average of children's Gini
# The tree picks the split that maximises this gain at each node
g_parent = gini([60, 40])
g_left   = gini([58, 2])
g_right  = gini([2, 38])
w_left, w_right = 60/100, 40/100
weighted_avg = w_left * g_left + w_right * g_right
gain = g_parent - weighted_avg
print(f"Parent Gini:         {g_parent:.3f}")
print(f"Left child Gini:     {g_left:.3f}  (weight={w_left:.2f})")
print(f"Right child Gini:    {g_right:.3f}  (weight={w_right:.2f})")
print(f"Weighted child Gini: {weighted_avg:.3f}")
print(f"Information Gain:    {gain:.3f}")

print("\n" + "=" * 60)
print("TASK 3 — Dataset inspection")
print("=" * 60)
# Check the dataset shape and class balance -- balanced classes make evaluation simpler
print(f"Shape: {df.shape}")
counts = df['label'].value_counts().sort_index()
for label, count in counts.items():
    print(f"  {CLASS_NAMES[label]:10s}: {count} ({count/len(df)*100:.1f}%)")
# Compare average feature values across classes to see which features separate them
print("\nFeature means by class:")
print(df.groupby('label')[FEATURES].mean().round(1).to_string())

# Sample connections to classify by hand -- practice thinking like a decision tree
connections = [
    {"name": "A", "connection_rate": 80,  "unique_dest_ports": 25, "bytes_sent": 1000},
    {"name": "B", "connection_rate": 20,  "unique_dest_ports": 3,  "bytes_sent": 200},
    {"name": "C", "connection_rate": 60,  "unique_dest_ports": 5,  "bytes_sent": 150000},
]
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Manual rule-based classification")
print("=" * 60)
# Walk the rules from top to bottom: the first question answered yes gives the verdict
for conn in connections:
    if conn["connection_rate"] > 100:
        verdict = "DoS"
    elif conn["unique_dest_ports"] > 20:
        verdict = "port_scan"
    elif conn["bytes_sent"] > 100000:
        verdict = "exfil"
    else:
        verdict = "benign"
    print(f"Connection {conn['name']} (rate={conn['connection_rate']}, ports={conn['unique_dest_ports']}, "
          f"bytes={conn['bytes_sent']}): {verdict}")
