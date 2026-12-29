# Anomaly Scoring

> Back to [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)

---

## What You Will Learn

- How distance from centroid functions as an anomaly score
- How to set a threshold on the anomaly score to flag suspicious connections
- How to verify that flagged anomalies overlap with true attack labels
- The limitations of K-Means for anomaly detection

---

## Concept: Distance as Anomaly Score

After K-Means, every sample belongs to a cluster. Its **anomaly score** = its distance from its assigned centroid.

- Normal samples are close to their centroid (low anomaly score)
- Attack samples that don't fit any normal cluster are far from all centroids (high score)

```python
# Distance from each sample to its own centroid
distances = np.min(kmeans.transform(X_scaled), axis=1)
```

**Anomaly score = distance from each sample to its nearest centroid**

| Sample                                 | Sits inside cluster? | Distance to nearest centroid | Verdict                  |
|:---------------------------------------|:--------------------:|:-----------------------------|:-------------------------|
| Typical normal connection (median)     |         yes          | **1.05**                     | low score → not flagged  |
| Typical attack (median)                |          no          | **3.85**                     | high score → **anomaly** |
| Quietest attack (a DoS at a DNS rate)  |         yes          | **0.76**                     | low score → **missed**   |

The reasoning is purely geometric: K-Means already pulled the dense, repetitive behaviours into tight balls around their centroids, so anything that lives in the empty space *between* the balls is by definition far from any known pattern — a candidate to investigate. The third row is the price of that reasoning: an attack that copies normal traffic sits inside a ball and scores like normal traffic.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_distance_concept.png" alt="2D scatter plot showing two cyan and violet point clouds, each with a black X marker labelled centroid A and centroid B. A green circular point near centroid A is connected to it with a short solid green line labelled 'normal, short distance'. A red star far from both centroids has a long dashed red line connecting it to centroid A labelled 'anomaly, far from every centroid'.">
  <div class="vis-caption">The geometric intuition. Normal points hug a centroid; anomalies sit in the empty space between them. The score is just "how far is your nearest centroid?".</div>
</div>

`kmeans.transform(X_scaled)` returns an (n, K) matrix of distances from each sample to each centroid. `np.min(..., axis=1)` gives the distance to the nearest centroid.

> **Want to go deeper?** [Anomaly detection (Wikipedia)](https://en.wikipedia.org/wiki/Anomaly_detection)

---

## Concept: Setting the Threshold

Choose a percentile threshold:

- Top 5% of distances are flagged as anomalous
- This is calibrated to your false-positive budget

**Anomaly score distribution at a glance**

| Score range                  | Share of samples     | Status                                                     |
|:-----------------------------|:---------------------|:-----------------------------------------------------------|
| 0.0 – 1.0                    | 44.5% of the dataset | obvious normals, close to a centroid (4 attacks hide here) |
| 1.0 – 2.75                   | 50.5%                | the rest of the clusters (23 quiet attacks hide here)      |
| **> 2.75 (95th percentile)** | **top 5%**           | **flagged as anomalies** (63 attacks, 87 false alarms)     |

The threshold (`2.75` here) is the 95th-percentile of the score distribution. Sliding it left raises the alert volume; sliding it right is more conservative. A purely statistical alternative is `mean + 2σ` (`2.82` here), which assumes a roughly Gaussian tail.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_anomaly_histogram.png" alt="Histogram of anomaly scores for 3000 connections. Cyan bars on the left form one tall hump around 1, red bars on the right show the top 5% flagged anomalies with a thin tail that reaches 8.75. A black dashed vertical line marks the 95th percentile threshold at 2.75. A note reports 150 of 3000 flagged, 63 true positives, 87 false alarms, precision 42.0%, recall 70.0%.">
  <div class="vis-caption">The lab anomaly score distribution. The red tail past the threshold contains 150 connections: 63 are real attacks, the other 87 are unusual but legitimate.</div>
</div>

**What sliding the threshold does on this dataset (90 attacks in 3,000 connections)**

| Threshold           | Flagged | True attacks | Precision |   Recall  |
|:--------------------|:-------:|:------------:|:---------:|:---------:|
| 90th percentile     |   300   |      71      |   0.237   |   0.789   |
| **95th percentile** | **150** |    **63**    | **0.420** | **0.700** |
| 97th percentile     |    90   |      57      |   0.633   |   0.633   |
| 99th percentile     |    30   |      28      |   0.933   |   0.311   |

A higher threshold gives cleaner alerts but misses more attacks. No threshold gives both, because the quiet attacks score like normal traffic.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_pr_recall_tradeoff.png" alt="Line chart with the threshold percentile from 80 to 99 on the x-axis. A cyan line labelled Precision rises from 0.12 to 0.93. An orange line labelled Recall stays near 0.8 up to the 92nd percentile and then falls to 0.31. The two lines cross at the 97th percentile, and a black dashed vertical line marks the default threshold at the 95th.">
  <div class="vis-caption">The same trade-off as a curve. Up to about the 92nd percentile a stricter threshold costs almost no recall and saves many false alarms; after that every gain in precision is paid for with missed attacks.</div>
</div>

Or use a statistical approach: mean + 2σ of distances.

---

## What Each Task Asks You to Do

### Task 1: Compute Anomaly Scores

Fit K-Means with K=4 on X_scaled. Compute the distance from each sample to its nearest centroid. Print distribution statistics.

### Task 2: Flag Anomalies

Set the threshold at the 95th percentile. Flag the top 5% as anomalous. Print how many flagged.

### Task 3: Verify with True Labels

Of the flagged anomalies, how many are actually attacks (true_label != 0)? Print: precision (fraction flagged that are attacks) and recall (fraction of all attacks that were flagged).

### Task 4 (BONUS) — Plot Anomaly Score Distribution

Plot a histogram of anomaly scores. Mark the threshold. Shade flagged anomalies in red.

---

## Expected Outputs

```text
TASK 1 — Anomaly score distribution
Mean:       1.294
Std:        0.764
Max:        8.752

TASK 2 — Flag top-5% anomalies
Threshold (95th pct): 2.749
Flagged anomalies: 150 / 3000 (5.0%)

TASK 3 — Verification: flagged anomalies vs true attacks
Total attacks in dataset: 90
True attacks in flagged:  63
Precision: 0.420  (of flagged, fraction are real attacks)
Recall:    0.700  (of all attacks, fraction were flagged)

Note: missed attacks are the quiet ones that look like normal traffic.
False alarms are normal connections at the edge of their cluster.
```

The score catches most attacks because they are rare and far from the four normal clusters. It misses 27 of 90: these copy normal traffic closely enough to stay under the threshold.

This works only while attacks are rare. If one attack type made up a large share of the traffic, K-Means would give it its own centroid and its samples would score as normal.

---

## Common Mistakes

| Mistake                                 | Consequence                                         | Fix                                                         |
|:----------------------------------------|:----------------------------------------------------|:------------------------------------------------------------|
| Using raw X (not scaled) for transform  | Distances are biased                                | Use X_scaled                                                |
| Expecting K-Means to catch all attacks  | Quiet attacks sit inside normal clusters            | Combine it with other detections (rules, supervised models) |
| Judging precision without the base rate | 0.420 looks poor, but only 3% of traffic is attacks | Compare with random flagging (0.030)                        |
| Setting threshold too low               | Too many false alarms                               | Raise it: 229 at the 90th percentile, 87 at the 95th        |

---

## Where next

- **Do the lab:** [Lab 4: Anomaly Scoring](handson.md)
- **Solution script:** [solution_anomaly_scoring.py](solution_anomaly_scoring.py)
- **Next lesson:** [Lesson 2.4: Cross-Validation & Overfitting](../../04_overfitting_crossval/README.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
