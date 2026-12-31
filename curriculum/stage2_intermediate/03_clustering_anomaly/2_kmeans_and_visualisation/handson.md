# Lab: How K-Means Works

You group the 3,000 connections with K-Means, draw the groups, and then check them against the true classes. You need about 20 minutes and the file `traffic_data.py` from the lab Learning Without Labels.

## Step 1: Scale and cluster (Task 1)

Create `02_kmeans_and_visualisation.py` next to `traffic_data.py`.

```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from traffic_data import X, true_classes

X_scaled = StandardScaler().fit_transform(X)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(X_scaled)

for c, n in enumerate(np.bincount(cluster_labels)):
    print(f"Cluster {c}: {n} connections")
```

```text
Cluster 0: 931 connections
Cluster 1: 832 connections
Cluster 2: 651 connections
Cluster 3: 586 connections
```

The data holds 900 web, 800 DNS, 650 remote admin and 560 file transfer connections. The groups come close, and three of them are clearly too large. The surplus is mostly the 90 attacks, which had to join somewhere.

> **Warning:** Leave out the scaler and you get no error, only worse groups. The byte counts then decide alone.

## Step 2: Draw the groups (Task 2)

PCA turns six features into two axes. It is used for the picture only.

```python
pca = PCA(n_components=2, random_state=42)
X_2d = pca.fit_transform(X_scaled)
print("Spread kept:", pca.explained_variance_ratio_.sum().round(2))

centres = pca.transform(kmeans.cluster_centers_)
plt.figure(figsize=(9, 7))
plt.scatter(X_2d[:, 0], X_2d[:, 1], c=cluster_labels, cmap='viridis', s=8, alpha=0.4)
plt.scatter(centres[:, 0], centres[:, 1], c='black', marker='X', s=150)
plt.title('K-Means clusters in PCA space')
plt.show()
```

```text
Spread kept: 0.6
```

Clusters 2 and 3 overlap in the picture. The missing 40% of the spread is what separates them. The black marks are the four centroids, moved into the same two axes with `transform()`.

## Step 3: Reveal the true classes (Task 3)

Draw the same points again, coloured by what they really are.

```python
normal = ['web', 'dns', 'remote_admin', 'file_transfer']
plt.figure(figsize=(9, 7))
for name in normal + ['port_scan', 'exfil', 'DoS']:
    points = X_2d[true_classes == name]
    plt.scatter(points[:, 0], points[:, 1], label=name,
                s=8 if name in normal else 30, alpha=0.6)
plt.title('True classes in PCA space')
plt.legend()
plt.show()
```

The four clouds match the four clusters. Some attacks lie outside, others in the middle of a cloud.

## Step 4: Count what each cluster holds (bonus, Task 4)

```python
print(pd.crosstab(cluster_labels, true_classes))
for c in range(4):
    counts = pd.Series(true_classes[cluster_labels == c]).value_counts()
    print(f"Cluster {c}: {counts.index[0]:<14} {counts.iloc[0] / counts.sum():.1%}")
```

The last four lines show the purity, the share of the largest class:

```text
Cluster 0: web            96.7%
Cluster 1: dns            96.2%
Cluster 2: remote_admin   99.5%
Cluster 3: file_transfer  94.9%
```

Find the columns `DoS`, `exfil` and `port_scan` in the table above these lines. All 30 exfiltrations are in cluster 3, all 30 DoS connections in cluster 1, and 28 of 30 port scans in cluster 0. A pure cluster is not a clean one.

## Check your work

The solution uses the same data and the same settings, so sizes and purities match yours. It gives each cluster and its class the same colour, and it saves the plots as pictures.
