# K-Means and Visualisation

> Back to [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)

---

## What You Will Learn

- How K-Means assigns every sample to one of K clusters
- How to use PCA to reduce 6D feature space to 2D for visualisation
- How to plot clusters and reveal the true labels after clustering
- How well K-Means clusters align with the normal traffic types, and where rare attacks end up

---

## Concept: K-Means Algorithm

K-Means iteratively:

1. Randomly initialise K centroid positions
2. Assign each sample to the nearest centroid
3. Recompute centroids as the mean of their assigned samples
4. Repeat until centroids stop moving

The result: K clusters, each with a centroid. Distance from centroid = "how typical" a sample is for its cluster. High distance = anomalous.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_kmeans_iterations.png" alt="Four side-by-side scatter panels labelled Iteration 0 through Iteration 3 showing the same 240 toy points coloured by cluster assignment. Black X markers show centroid positions. The centroids start in poor positions and migrate to the centre of each colour group across iterations.">
  <div class="vis-caption">K-Means in action on a four-blob toy dataset. Centroids (black X) start in deliberately bad positions and converge in three iterations: assign → recompute → assign → done.</div>
</div>

> **Want to go deeper?** [k-means clustering (Wikipedia)](https://en.wikipedia.org/wiki/K-means_clustering)

---

## Concept: PCA for Visualisation

Our feature space is 6D — impossible to plot directly. PCA (Principal Component Analysis) projects to 2D by finding the two directions of maximum variance. This is only for **visualisation** — the actual K-Means runs on all 6 features.

```python
from sklearn.decomposition import PCA
pca = PCA(n_components=2)
X_2d = pca.fit_transform(X_scaled)

# X_2d.shape = (3000, 2)
```

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_kmeans_pca.png" alt="2D PCA scatter plot of 3000 connections coloured by K-Means cluster: cluster 0 cyan with 931 samples, cluster 1 violet with 832, cluster 2 grey with 651 and cluster 3 brown with 586. Each cluster has the colour of the normal behaviour it mostly holds. Four black X markers mark the centroids in PCA space.">
  <div class="vis-caption">The lab run of K-Means with K=4 on the six scaled features, projected to 2-D with PCA. Four clusters, four centroids, one per normal behaviour. The two components keep 60% of the variance, so clusters 2 and 3 overlap here although K-Means separates them in six dimensions.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_purity_grid.png" alt="Heatmap with one row per K-Means cluster and one column per true class. Cluster 0 holds all 900 web connections and 28 port scans; cluster 1 holds all 800 dns connections, 2 port scans and all 30 DoS; cluster 2 holds 648 remote_admin; cluster 3 holds 556 file_transfer and all 30 exfil. A red line separates the four normal classes on the left from the three attack classes on the right.">
  <div class="vis-caption">Cluster versus true class. The dark diagonal shows one normal behaviour per cluster, with purities from 94.9% to 99.5%. The attacks have no row of their own: they hide in the cluster of the behaviour they imitate.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Scale and Fit K-Means

Scale X with StandardScaler. Fit `KMeans(n_clusters=4, random_state=42)`. Print cluster sizes. Check if they roughly match the four normal behaviours (900 web, 800 DNS, 650 remote admin, 560 file transfer).

### Task 2: PCA to 2D and Plot Clusters

Reduce to 2D with PCA. Plot each cluster with a different colour. Add centroids marked with an X. Title: "K-Means Clusters in PCA Space".

### Task 3: Reveal True Labels

Colour the same 2D scatter by true class labels (not cluster assignments). Compare visually to Task 2. Compute the overlap: what fraction of each true class ended up in a single dominant cluster?

### Task 4 (BONUS) — Cluster Purity

For each cluster, count how many samples of each true class it contains. Compute purity = (majority class count) / (cluster size). Print purity for each cluster.

---

## Expected Outputs

```text
TASK 1 — K-Means clustering (k=4)
Cluster sizes:
  Cluster 0: 931 samples
  Cluster 1: 832 samples
  Cluster 2: 651 samples
  Cluster 3: 586 samples

TASK 2 — PCA visualisation of clusters
Cluster scatter plot created.

TASK 3 — Reveal true labels for comparison
True label scatter created.

TASK 4 (BONUS) — Cluster purity analysis
Cluster | Dominant class |  Purity |  Size
      0 |            web |   96.7% |   931
      1 |            dns |   96.2% |   832
      2 |   remote_admin |   99.5% |   651
      3 |  file_transfer |   94.9% |   586
```

K-Means recovers the four normal behaviours without labels: at least 99% of every normal behaviour ends up in one cluster. The 90 attacks are too rare to earn a cluster of their own, so they join the behaviour they imitate and lower its purity by a few percent. All 30 exfiltrations sit in the file transfer cluster and all 30 DoS connections in the DNS cluster.

---

## Common Mistakes

| Mistake                              | Consequence                                                      | Fix                                     |
|:-------------------------------------|:-----------------------------------------------------------------|:----------------------------------------|
| Running K-Means without scaling      | bytes_sent (40-229000) dominates; clusters ignore other features | Always StandardScale before K-Means     |
| Using K-Means result as ground truth | K-Means clusters ≠ true classes (labels unknown)                 | Validate clusters with domain knowledge |
| Expecting perfect purity             | Real data overlaps; K-Means is approximate                       | Purity > 85% is good                    |
| Trusting high purity to mean "clean" | Rare attacks hide in a cluster that is 95% pure                  | Score distance to the centroid as well  |

---

## Where next

- **Do the lab:** [Lab 2: K-Means and Visualisation](handson.md)
- **Solution script:** [solution_kmeans_and_visualisation.py](solution_kmeans_and_visualisation.py)
- **Next exercise:** [Choosing K](../3_choosing_k/lecture.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
