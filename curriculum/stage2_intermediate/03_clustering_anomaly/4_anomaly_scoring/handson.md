# Lab: Anomaly Scoring

You turn the distance to the nearest centroid into an alarm and count how many attacks it catches. You need about 20 minutes and the file `traffic_data.py` from the lab Learning Without Labels.

## Step 1: Score every connection (Task 1)

Create `04_anomaly_scoring.py` next to `traffic_data.py`. The model is the one from the lab How K-Means Works, with K=4.

```python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from traffic_data import X, true_labels

X_scaled = StandardScaler().fit_transform(X)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10).fit(X_scaled)

all_distances = kmeans.transform(X_scaled)     # 3,000 rows, 4 centroids
anomaly_scores = np.min(all_distances, axis=1)
print(f"Mean {anomaly_scores.mean():.3f}, std {anomaly_scores.std():.3f}")
print(f"Min  {anomaly_scores.min():.3f}, max {anomaly_scores.max():.3f}")
```

```text
Mean 1.294, std 0.764
Min  0.379, max 8.752
```

> **Warning:** Pass `X_scaled` to `transform()`, never `X`. The centroids live in scaled units, so raw values give huge distances that mean nothing.

## Step 2: Set the threshold (Task 2)

```python
threshold = np.percentile(anomaly_scores, 95)
flagged = anomaly_scores > threshold
print(f"Threshold: {threshold:.3f}")
print(f"Flagged:   {flagged.sum()} of {len(flagged)}")
```

```text
Threshold: 2.749
Flagged:   150 of 3000
```

The 95th percentile always flags 5%, whether attacks happen or not. It sets the size of the work list, not the truth.

In live use you compute the line once, on the training traffic, and keep it. New connections are compared with that fixed value. Only then does a bad week raise more alerts than a quiet one.

## Step 3: Check against the labels (Task 3)

```python
is_attack = true_labels != 0
caught = (flagged & is_attack).sum()
print(f"Attacks caught: {caught} of {is_attack.sum()}")
print(f"Precision: {caught / flagged.sum():.3f}")
print(f"Recall:    {caught / is_attack.sum():.3f}")
```

```text
Attacks caught: 63 of 90
Precision: 0.420
Recall:    0.700
```

Compare the precision with the share of attacks in the data, which is 0.030. An alert is 14 times more likely to be an attack than a random connection. Precision could not exceed 0.600 here, because 150 alerts face only 90 attacks.

## Step 4: Move the threshold

Before you run this, guess: how many of the 27 missed attacks do you find if you double the alerts?

```python
for p in (90, 95, 97, 99):
    alarm = anomaly_scores > np.percentile(anomaly_scores, p)
    hits = (alarm & is_attack).sum()
    print(f"{p}th: {alarm.sum():>3} alerts, {hits} attacks,"
          f" precision {hits / alarm.sum():.2f}")
```

```text
90th: 300 alerts, 71 attacks, precision 0.24
95th: 150 alerts, 63 attacks, precision 0.42
97th:  90 alerts, 57 attacks, precision 0.63
99th:  30 alerts, 28 attacks, precision 0.93
```

Only eight more. The remaining 19 attacks look like normal traffic to this score.

## Step 5: Draw the distribution (bonus, Task 4)

```python
plt.figure(figsize=(9, 5))
plt.hist(anomaly_scores[~flagged], bins=60, color='steelblue', label='Not flagged')
plt.hist(anomaly_scores[flagged], bins=30, color='red', label='Flagged')
plt.axvline(threshold, color='black', linestyle='--')
plt.xlabel('Distance to the nearest centroid')
plt.legend()
plt.show()
```

The bulk lies around 1, and the flagged part forms a long thin tail to the right. Remember that 27 attacks hide in the blue part.

## Check your work

The solution prints the same threshold, precision and recall. It has no Step 4, prints more headings, and saves the histogram as a picture.
