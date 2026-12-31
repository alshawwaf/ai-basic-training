# k-Means Clustering

Most security data has no labels. This lesson groups connections by behaviour, without telling the model what an attack is, and then flags what lies far from every group.

All texts and labs use one generated data set with 3,000 connections. 2,910 of them are normal and belong to four behaviours: web, DNS, remote admin and file transfer. The other 90 (3%) are port scans, data exfiltrations and DoS connections. The model never sees which is which.

## The steps and their texts

| Step | What it answers | Read | Lab | Solution |
|:--|:--|:--|:--|:--|
| Learning Without Labels | What can you find when nobody gives you answers? | [Lecture](1_unsupervised_framing/lecture.md) | [Lab 1](1_unsupervised_framing/handson.md) | [Script](1_unsupervised_framing/solution_unsupervised_framing.py) |
| How K-Means Works | How do groups appear by distance alone? | [Lecture](2_kmeans_and_visualisation/lecture.md) | [Lab 2](2_kmeans_and_visualisation/handson.md) | [Script](2_kmeans_and_visualisation/solution_kmeans_and_visualisation.py) |
| Choosing K | How many groups are there? | [Lecture](3_choosing_k/lecture.md) | [Lab 3](3_choosing_k/handson.md) | [Script](3_choosing_k/solution_choosing_k.py) |
| Anomaly Scoring | Which connections deserve an alert? | [Lecture](4_anomaly_scoring/lecture.md) | [Lab 4](4_anomaly_scoring/handson.md) | [Script](4_anomaly_scoring/solution_anomaly_scoring.py) |

## What the labs measure

| Question | Result |
|:--|:--|
| Does K-Means find the four behaviours? | Yes, with a purity from 94.9% to 99.5% |
| Which K fits best? | 4, with the highest silhouette score of 0.466 |
| How many of the 90 attacks are among the top 5% of scores? | 63, with 87 false alarms |
| How many would 150 random picks hold? | About 5 |

## Run the labs and solutions

The labs share the file `traffic_data.py`, which you write in the first lab. Each solution stands on its own. From the main folder of the project, run:

```bash
cd curriculum/stage2_intermediate/03_clustering_anomaly
python 1_unsupervised_framing/solution_unsupervised_framing.py
```

> **Takeaway:** You do not need to know what an attack looks like. You need to know what normal looks like, and how many surprises your team can check.
