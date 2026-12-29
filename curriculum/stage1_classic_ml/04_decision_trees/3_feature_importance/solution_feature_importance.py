import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split

# A Windows pipe cannot write "✓" in its default encoding, so print UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

np.random.seed(42)
n_per_class = 500

# Generate synthetic network traffic with distinct statistical profiles per attack type
def make_traffic():
    benign = pd.DataFrame({
        'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
        'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
        'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
        'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
        'failed_connections': np.random.poisson(1, n_per_class),
        'label': 0
    })
    port_scan = pd.DataFrame({
        'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
        'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
        'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
        'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
        'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
        'failed_connections': np.random.poisson(4, n_per_class),
        'label': 1
    })
    exfil = pd.DataFrame({
        'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
        'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
        'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
        'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
        'failed_connections': np.random.poisson(0.7, n_per_class),
        'label': 2
    })
    dos = pd.DataFrame({
        'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
        'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
        'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
        'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
        'failed_connections': np.random.poisson(3, n_per_class),
        'label': 3
    })
    return pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
        frac=1, random_state=42
    )
df = make_traffic()
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES    = ['connection_rate', 'bytes_sent', 'bytes_received',
               'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']
X = df[FEATURES]
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
# Train the tree first -- feature importances come from the trained model
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)

print("=" * 60)
print("TASK 1 — Feature importances (sorted)")
print("=" * 60)
# feature_importances_ = total Gini reduction each feature contributed across all splits
# Higher value means the feature was more useful for separating classes
importances = model.feature_importances_
imp_df = pd.DataFrame({'feature': FEATURES, 'importance': importances})
imp_df = imp_df.sort_values('importance', ascending=False)
print(imp_df.to_string(index=False))
# Importances always sum to 1.0 -- they are normalised proportions
total = importances.sum()
print(f"\nSum of importances: {total:.3f} {'✓' if abs(total-1.0)<0.001 else '✗'}")

print("\n" + "=" * 60)
print("TASK 2 — Feature importance bar chart")
print("=" * 60)
print("Bar chart created.")
# Ascending order puts the most important feature at the top of a horizontal bar chart
sorted_df = imp_df.sort_values('importance', ascending=True)
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.barh(sorted_df['feature'], sorted_df['importance'], color='steelblue')
# Label each bar with its numeric importance value
for bar, val in zip(bars, sorted_df['importance']):
    ax.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center')
ax.set_xlabel('Feature Importance (Mean Decrease in Impurity)')
ax.set_title('Decision Tree Feature Importance — Network Traffic Classifier')
plt.tight_layout()
plt.show()

print("\n" + "=" * 60)
print("TASK 3 — Top-3 feature model vs full model")
print("=" * 60)
# Train a new tree using only the 3 most important features
# This tests whether the remaining features actually add value
top3 = imp_df.nlargest(3, 'importance')['feature'].tolist()
print(f"Top-3 features: {top3}")
model_top3 = DecisionTreeClassifier(max_depth=4, random_state=42)
model_top3.fit(X_train[top3], y_train)
# Compare: a small accuracy drop means the other features are mostly redundant
acc_full = model.score(X_test, y_test)
acc_top3 = model_top3.score(X_test[top3], y_test)
print(f"Full model accuracy:  {acc_full:.3f}")
print(f"Top-3 model accuracy: {acc_top3:.3f}")
print(f"Accuracy drop:        {acc_full - acc_top3:.3f}")

print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Security interpretation")
print("=" * 60)
print("\n--- Exercise 3 complete. Move to ../4_depth_and_overfitting/solution_depth_and_overfitting.py ---")
# Map each feature to its security meaning -- why did the tree find it useful?
interpretations = {
  "connection_rate":    "Highest importance — DoS is identified by extreme rate.",
  "bytes_sent":         "Separates exfil (very high) from port scans (very low).",
  "unique_dest_ports":  "Port scans hit many ports; benign/exfil hit very few.",
  "duration_seconds":   "Exfil connections last about a minute; DoS/port scans last seconds.",
  "failed_connections": "Port scans produce many failed connections; benign has few.",
  "bytes_received":     "Benign receives more data; attacks mostly send or probe.",
}
for feature, interp in interpretations.items():
  print(f"{feature:22s}: {interp}")
