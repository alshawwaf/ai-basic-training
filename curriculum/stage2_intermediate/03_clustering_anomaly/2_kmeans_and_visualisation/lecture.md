# How K-Means Works

You can see dense clouds in a picture with two axes. A connection in the lab has six features, and nobody can look at six axes. K-Means finds the clouds by distance instead. You tell it how many groups you want, and it returns the centre of each group and a group number for every connection.

## Two moves, repeated until nothing changes

The centre of a group is called a **centroid**. It is the average of all its members: average rate, average bytes, and so on. K-Means finds the centroids like this:

1. Place K centroids, for example on K random connections.
2. **Assign:** each connection joins its nearest centroid.
3. **Move:** each centroid goes to the average of its members.
4. Repeat 2 and 3 until no connection changes its group.

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_kmeans_iterations.png" alt="Four panels show 240 example points and four centroids, marked X. The centroids start between the clouds and reach the middle of one cloud each after three rounds."><div class="vis-caption">240 made-up points, not the lab data. The start is bad on purpose, and three rounds are enough to put each centroid in the middle of a cloud.</div></div>

The loop only ever improves the current picture. A bad start can end in a stable but poor result, with one cloud cut in two and two others sharing a centroid. In a test with the lab data, purely random starts reached the best result in 97 of 200 runs. So scikit-learn spreads its starting points out, and `n_init=10` runs the whole loop ten times and keeps the tightest result.

## Distance needs scaled features

"Nearest" means the straight-line distance over all six features. In the lab, `bytes_sent` runs up to about 229,000 and `duration_seconds` up to 487. Without scaling, the two byte counts make up more than 99.9% of the distance, and the other four features count for nothing.

The effect is real. On raw numbers, DNS and most of remote admin end up in one group. The 150 connections farthest from their centroid then contain 19 attacks. After `StandardScaler` they contain 63. You know the scaler from the lesson Feature Engineering; here it decides whether the method works.

```python
X_scaled = StandardScaler().fit_transform(X)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(X_scaled)
```

## Six dimensions on a flat screen

To draw the result you need two axes. **PCA** (principal component analysis) computes two new axes, each a mix of all six features, that keep as much of the spread as possible. In the lab they keep 60%. K-Means does not use them: it works with all six features, and PCA only draws the picture.

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_kmeans_pca.png" alt="PCA picture of the 3,000 connections in four colours: cluster 0 with 931 connections, cluster 1 with 832, cluster 2 with 651 and cluster 3 with 586. Clusters 2 and 3 overlap."><div class="vis-caption">Clusters 2 and 3 overlap in the picture because 40% of the spread is missing. In six dimensions K-Means separates them.</div></div>

So an overlap in a PCA picture proves nothing. Check the clusters with numbers before you call them mixed.

## What is inside the clusters

Now the true labels may come out. The table counts them for each cluster. **Purity** is the share of the most common class.

| Cluster | Mostly | Purity | Attacks inside |
|:--|:--|--:|:--|
| 0 | Web | 96.7% | 28 port scans |
| 1 | DNS | 96.2% | 30 DoS, 2 port scans |
| 2 | Remote admin | 99.5% | None |
| 3 | File transfer | 94.9% | 30 exfiltrations |

K-Means found the four behaviours without hearing their names. It did not find the attacks. They are too few to pull a centroid towards them, so each joins the behaviour it imitates. A cluster that is 95% pure looks clean and still holds 30 exfiltrations.

> **Security angle:** A cluster is a behaviour, not a verdict. Use the clusters to answer a question every network team knows: "which kinds of traffic do we have, and which machines do what?" A server that moves from the DNS cluster to the file transfer cluster overnight deserves a call, whatever its firewall rule says.

<!-- keeps the two boxes apart -->

> **Takeaway:** K-Means sorts traffic into K behaviours by distance. Scale the features first, start several times, and do not expect rare attacks to form a group of their own.
