# k-Means Clustering

Most security data has no labels. K-means groups connections by similarity, and anything far from every group is worth investigating. You choose the number of clusters, score anomalies by distance, and check the result against the known labels.

---

## Concept: Finding Groups Without Labels

In supervised learning, every training sample has a label. In unsupervised learning, **there are no labels** — the algorithm must find structure in the data on its own.

**k-Means clustering** groups data points into `k` clusters based on similarity. Points within the same cluster are close to each other; points in different clusters are far apart.

---

## Why This Matters for Security

You almost never have a perfectly labelled dataset of "attacks." What you *do* have is lots of connection logs. k-Means can:

1. Identify **behavioural clusters** in your network (normal users, servers, IoT devices)
2. Flag **outliers** — connections that don't belong to any known cluster
3. **Baseline normal behaviour** without needing a single labelled sample

> **"I don't need to know what an attack looks like. I just need to know when something looks different from normal."**

---

## How k-Means Works

1. Choose `k` (number of clusters)
2. Place `k` centroids randomly
3. Assign each point to the nearest centroid
4. Move each centroid to the mean of its assigned points
5. Repeat steps 3-4 until assignments stop changing

```text
  bytes_sent
    ^
    |   o o           x x x         o = cluster 1 (normal traffic)
    |  o o o           x x          x = cluster 2 (heavy transfer)
    |   o o                         * = cluster 3 (short bursts)
    |                               ! = outlier (anomaly)
    |        * * *
    |         * *
    |          *
    |                        !
    +--------------------------> duration
```

```mermaid
flowchart LR
    A["Start: random\ncentroids"] --> B["Assign each point\nto nearest centroid"]
    B --> C["Move centroids\nto cluster mean"]
    C --> D{"Assignments\nchanged?"}
    D -- Yes --> B
    D -- No --> E["Done:\nstable clusters"]
    style E fill:#5cb85c,color:#fff
```

---

## Choosing k: The Elbow Method

Plot inertia (sum of squared distances to nearest centroid) vs k. The "elbow" where the curve bends is usually the right k.

Say you have scaled your network connection features into a matrix `X`. Try k from 1 to 10 and record how tightly each k clusters the data:

```python
inertias = []
for k in range(1, 11):
    km = KMeans(n_clusters=k).fit(X)
    inertias.append(km.inertia_)
```

---

## Anomaly Detection with Clustering

After clustering normal traffic:

1. Fit k-Means on baseline (known-good) data
2. For each new connection, measure its **distance to its nearest centroid**
3. If distance > threshold → flag as anomalous

Say you have scaled two weeks of baseline traffic and fitted k-Means on it as `km`. Scale new connections with the same scaler into `X_new`, then score them like this:

```python
distances = km.transform(X_new).min(axis=1)
anomalies = X_new[distances > threshold]
```

---

## Key sklearn API

```python
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

km = KMeans(n_clusters=3, random_state=42, n_init=10)
km.fit(X_scaled)

labels = km.labels_  # cluster assignment per point
centers = km.cluster_centers_  # centroid coordinates
```

---

## Important: Always Scale Before Clustering

k-Means uses Euclidean distance, so the features with the largest numbers win. In the lab data `bytes_sent` ranges from 40 to 229,000 and `duration_seconds` from 0 to 487. Without scaling, the two byte counts make up more than 99.9% of the squared distance between connections, and the duration counts for nothing. StandardScaler normalises all features to the same scale.

---

## What to Notice When You Run It

1. The elbow plot — where does k-Means stop improving significantly?
2. The cluster visualisation — do the clusters make semantic sense?
3. The anomaly detection results — are the flagged connections actually unusual?

---

## Workshop: Network Anomaly Detection with K-Means Clustering

You will apply K-Means clustering to unlabelled network traffic to discover behavioural groups. Normal traffic forms dense, predictable clusters; most attacks become outliers with high distance to any centroid, and a few quiet ones hide inside the clusters. You will choose the right number of clusters, score anomalies by centroid distance, and check how many of your anomalies are real attacks by using the known labels.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **Unsupervised Framing** | No labels available, what clustering finds | [Lecture](1_unsupervised_framing/lecture.md) | [Lab](1_unsupervised_framing/handson.md) | [Solution](1_unsupervised_framing/solution_unsupervised_framing.py) |
| 2 | **K-Means and Visualisation** | KMeans, PCA to 2D, colour-coded cluster plot | [Lecture](2_kmeans_and_visualisation/lecture.md) | [Lab](2_kmeans_and_visualisation/handson.md) | [Solution](2_kmeans_and_visualisation/solution_kmeans_and_visualisation.py) |
| 3 | **Choosing K** | Elbow method, silhouette score | [Lecture](3_choosing_k/lecture.md) | [Lab](3_choosing_k/handson.md) | [Solution](3_choosing_k/solution_choosing_k.py) |
| 4 | **Anomaly Scoring** | Distance from centroid, threshold, flag top anomalies | [Lecture](4_anomaly_scoring/lecture.md) | [Lab](4_anomaly_scoring/handson.md) | [Solution](4_anomaly_scoring/solution_anomaly_scoring.py) |

### Run a solution

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage2_intermediate/03_clustering_anomaly/1_unsupervised_framing/solution_unsupervised_framing.py
```

---

## Where next

- **Next lesson:** [Lesson 2.4: Cross-Validation & Overfitting](../04_overfitting_crossval/README.md)
- **Stage index:** [Stage 2: Intermediate ML](../README.md)
