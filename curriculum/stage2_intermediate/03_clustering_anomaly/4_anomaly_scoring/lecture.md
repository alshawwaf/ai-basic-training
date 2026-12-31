# Anomaly Scoring

The four groups are found, and all 90 attacks sit inside them with a harmless group number. The number does not help you, but the position does. Most attacks lie at the far edge of their group. The distance to the nearest centroid becomes the alarm.

## The score is a distance

`kmeans.transform()` returns the distance from every connection to every centroid. The smallest of the four is the **anomaly score**.

```python
all_distances = kmeans.transform(X_scaled)      # 3,000 rows, 4 columns
anomaly_scores = np.min(all_distances, axis=1)
```

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_distance_concept.png" alt="Drawing of two point clouds with their centroids A and B. A normal point lies close to centroid A. An anomaly, drawn as a star, lies far from both and is joined to centroid A by a long dashed line."><div class="vis-caption">A drawing, not a measurement. The score does not say what the star is, only that no known behaviour is near it.</div></div>

In the lab, the typical normal connection scores 1.05 and the typical attack 3.85. The two sides overlap, though. The quietest attack is a DoS connection at the rate of ordinary DNS. It scores 0.76, lower than most normal traffic.

## The threshold is a budget

A score needs a line above which someone gets an alert. The usual choice is a percentile: at the 95th, the top 5% are flagged. In the lab that line is at 2.75 and gives 150 alerts. A common alternative, the mean plus two standard deviations, lands at 2.82 and hardly differs.

| Threshold | Alerts | Attacks caught (of 90) | Precision | Recall |
|:--|--:|--:|--:|--:|
| 90th percentile | 300 | 71 | 0.24 | 0.79 |
| 95th percentile | 150 | 63 | 0.42 | 0.70 |
| 97th percentile | 90 | 57 | 0.63 | 0.63 |
| 99th percentile | 30 | 28 | 0.93 | 0.31 |

Doubling the alerts from 150 to 300 finds only eight more attacks. The rest copy normal traffic too well. So the percentile is less a property of the data than of your team: how many alerts can it check?

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_pr_recall_tradeoff.png" alt="Line chart for thresholds from the 80th to the 99th percentile. Precision rises from 0.12 to 0.93. Recall stays near 0.8 up to the 92nd percentile and then falls to 0.31."><div class="vis-caption">Up to about the 92nd percentile a stricter line costs almost no attacks and saves many false alarms. After that you pay for precision with recall.</div></div>

A precision of 0.42 sounds poor until you compare it. Only 3% of the connections are attacks, so 150 random picks would hold about five. The score finds 63 and has never seen a label.

## Normal does not stay normal

The centroids describe the traffic of the week they were trained on. Then someone rolls out a new video app. In a test we added 600 such connections to the lab data and scored them with the old model. All 600 were flagged, and the share of alerts jumped from 5% to 21%. Nothing was wrong with the model. The network had changed. This is **concept drift**.

The cure is to retrain on recent data. In the test, a model with a fifth group gave the app its own centroid. With a new line at the 95th percentile it raised 180 alerts instead of 750, and it still caught 62 of the 90 attacks. Before you retrain, look at what is new. If the change is an intruder, retraining teaches the model to accept it.

## Where the method ends

- It misses attacks that look normal. 27 of 90 stay below the line in the lab.
- It works only while attacks are rare. A flood of similar attacks gets its own centroid and scores low.
- It expects round, similar-sized groups. For long or irregular shapes, look at DBSCAN or Gaussian mixture models.

> **Security angle:** Products for user and entity behaviour analytics (UEBA) rest on the same idea: learn a baseline for each user or machine and score the difference. Their methods are more refined, but two questions stay useful in any demo. How many alerts a day does it raise at the default setting? And what happens in the week after a big change?

<!-- keeps the two boxes apart -->

> **Takeaway:** Distance from normal finds many attacks without a single label. The threshold is set by how many alerts your team can check, and the baseline must be renewed as the network changes.
