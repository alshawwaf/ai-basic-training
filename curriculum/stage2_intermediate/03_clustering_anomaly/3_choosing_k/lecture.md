# Choosing K

> Back to [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)

---

## What You Will Learn

- What the inertia (elbow) method shows when choosing K
- What silhouette score measures and how to use it
- How to combine both methods to choose a defensible K value
- Why the "right" K depends on your security goals, not just the metrics

---

## Concept: Elbow Method (Inertia)

Inertia = sum of squared distances from each sample to its nearest centroid. Lower inertia = tighter clusters, but K=N (every point is its own cluster) has inertia=0 trivially.

**The same dataset measured two ways across `K = 2..7`**

|   K   | Inertia (lower is tighter clusters) | Silhouette (higher is better) | What this row tells you                                      |
|:-----:|:-----------------------------------:|:-----------------------------:|:-------------------------------------------------------------|
|   2   |                12980                |              0.30             | too few clusters; both metrics weak                          |
|   3   |                 8776                |              0.42             | improving but still merging real groups                      |
| **4** |               **6773**              |            **0.47**           | the **elbow** in inertia *and* the peak silhouette, chosen K |
|   5   |                 6021                |              0.46             | inertia gain shrinks from 2003 to 752; silhouette no better  |
|   6   |                 5299                |              0.42             | inertia falls only slowly, silhouette drops further          |
|   7   |                 4765                |              0.39             | clearly past the elbow                                       |

Both metrics point to `K = 4`, although the silhouette for `K = 5` is close behind (0.4660 against 0.4613). **Inertia** is the curve that drops steeply then flattens — its "elbow" marks the K where extra clusters stop buying tightness. **Silhouette** is a separate score that peaks at the K where samples sit nicely inside their own cluster and far from neighbouring clusters. When the two methods agree, you have a defensible choice; when they disagree or a score is nearly tied, lean on domain knowledge. Here four clusters match four normal behaviours (web, DNS, remote admin, file transfer), while the fifth only collects connections with two or more failed connections. The rare attacks do not count towards K: they are the outliers you want to find, not a cluster you want to model.

Plot inertia vs K. Look for the "elbow" where inertia drops steeply then flattens. The elbow suggests the K where adding more clusters gives diminishing improvement.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_elbow_curve.png" alt="Line chart of inertia versus K from K=2 to K=10 with cyan circle markers. The line drops steeply from 12980 at K=2 to 8776 at K=3 and 6773 at K=4, then falls slowly to 3714 at K=10. An orange dashed vertical line marks the elbow at K=4.">
  <div class="vis-caption">The lab elbow curve. Inertia is roughly halved going from K=2 to K=4. After that each extra cluster removes about 750 or less.</div>
</div>

> **Want to go deeper?** [k-means clustering (Wikipedia)](https://en.wikipedia.org/wiki/K-means_clustering)

---

## Concept: Silhouette Score

For each sample:

- a = mean distance to other samples in same cluster
- b = mean distance to samples in the nearest other cluster
- s = (b - a) / max(a, b)

Ranges from -1 (wrong cluster) to +1 (perfect cluster). Mean silhouette score across all samples is a single quality number.

Higher = better. Typical values for good clustering: 0.3–0.7.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_silhouette_curve.png" alt="Line chart of silhouette score versus K from K=2 to K=10 with violet square markers. The score climbs from 0.302 at K=2 to a peak of 0.466 at K=4, highlighted with an orange ring. K=5 is almost as high at 0.461, then the score falls to 0.376 at K=10, with a small rise at K=9.">
  <div class="vis-caption">Silhouette score across the same K range. The peak at K=4 sits exactly where the elbow is, but K=5 is close behind. The elbow and the four known behaviours settle the choice.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_silhouette_diagram.png" alt="Silhouette diagram for K=4 on 500 sampled connections, with four horizontal bands of bars, one per cluster: C0 web in cyan, C1 dns in violet, C2 remote_admin in grey and C3 file_transfer in brown. Within each band the bars are sorted. Most bars reach past 0.4, dns reaches furthest at 0.68, none is negative, and a vertical dashed line marks the mean at 0.47.">
  <div class="vis-caption">Per-sample silhouette diagram for K=4. Each band is one cluster; the bars past the dashed mean line are samples comfortably inside their cluster, and the short bars are samples close to another cluster.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Compute Inertia for K=2 to K=10

Run K-Means for each K. Record inertia. Plot the elbow curve.

### Task 2: Compute Silhouette Score for K=2 to K=10

Compute mean silhouette score for each K. Plot. Identify the K with the highest score.

### Task 3: Pick K

Based on both methods, choose K and justify your choice in a print statement.

### Task 4 (BONUS) — Silhouette Plot

Create a full silhouette diagram for your chosen K (visualise per-sample silhouette values grouped by cluster).

---

## Expected Outputs

```text
TASK 1 — Elbow method (inertia vs K)
   K    Inertia
   2    12980.1
   3     8776.3
   4     6773.1
   5     6021.3
...

TASK 2 — Silhouette scores
   K   Silhouette
   2       0.3020
   3       0.4214
   4       0.4660
   5       0.4613
...
Highest silhouette score at K=4: 0.4660

TASK 3 — Chosen K and justification
Chosen K: 4
```

The elbow is at K=4 and so is the highest silhouette. This matches the 4 normal behaviours in the traffic.

---

## Common Mistakes

| Mistake                                     | Consequence                        | Fix                              |
|:--------------------------------------------|:-----------------------------------|:---------------------------------|
| Not scaling before computing silhouette     | Score is meaningless               | Scale first                      |
| Choosing K based solely on elbow            | Elbow can be ambiguous             | Always also compute silhouette   |
| Expecting K to perfectly match true classes | K-Means may split or merge classes | Use domain knowledge to validate |

---

## Where next

- **Do the lab:** [Lab 3: Choosing K](handson.md)
- **Solution script:** [solution_choosing_k.py](solution_choosing_k.py)
- **Next exercise:** [Anomaly Scoring](../4_anomaly_scoring/lecture.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
