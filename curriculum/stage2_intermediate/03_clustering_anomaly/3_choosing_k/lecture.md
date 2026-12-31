# Choosing K

K-Means asks for the number of groups before it starts, and it never complains. Ask for two groups and you get two; ask for ten and you get ten. Nobody can read the right number off a raw log. Two measurements narrow it down, and your knowledge of the network decides.

## Inertia: look for the bend

**Inertia** adds up the squared distance from every connection to its centroid. A small value means tight groups. It has one weakness: it always falls when K grows. With one group for each connection it would be zero, and you would have learned nothing.

So you do not look for the smallest value. You look for the point where another group stops paying off. The curve bends there like an elbow, which gives the **elbow method** its name.

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_elbow_curve.png" alt="Line chart of inertia for K from 2 to 10. It falls steeply from 12,980 at K=2 to 8,776 at K=3 and 6,773 at K=4, then slowly to 3,714 at K=10. A dashed line marks the elbow at K=4."><div class="vis-caption">The fourth group removes about 2,000 of inertia. The fifth removes only 752, and every later one less than that.</div></div>

## Silhouette: look for the peak

Inertia asks whether groups are tight. The **silhouette score** also asks whether they are apart. For one connection it compares two averages: the distance to its own group (a) and to the next group (b).

```python
s = (b - a) / max(a, b)
```

If its own group is 1 away and the next one 3, the score is (3 - 1) / 3 = 0.67. A score near 0 means the connection sits on the border. Below 0 it is closer to the other group.

The mean over all connections gives one number for each K, and here the highest wins. Comparing every pair is slow, so the lab uses a sample of 1,000 connections.

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_silhouette_curve.png" alt="Line chart of the silhouette score for K from 2 to 10. It climbs from 0.302 at K=2 to a peak of 0.466 at K=4. K=5 follows with 0.461, and K=10 has 0.376."><div class="vis-caption">The peak is at K=4, exactly where inertia bends. K=5 is only 0.005 lower, which is too close to decide by this score alone.</div></div>

## When the numbers do not decide

The table puts both curves next to what the groups contain. You learn the last column only by looking into them.

| K | Inertia | Silhouette | What the groups are |
|--:|--:|--:|:--|
| 2 | 12,980 | 0.302 | DNS, and everything else |
| 3 | 8,776 | 0.421 | Remote admin and file transfer share a group |
| 4 | 6,773 | 0.466 | One group for each behaviour |
| 5 | 6,021 | 0.461 | The fifth collects rows with two or more failures |
| 6 | 5,299 | 0.415 | Web is cut in two |

The fifth group mixes web, DNS, remote admin and file transfer. What they share is a few failed connections, which is not a behaviour anyone would name. So the lab takes K=4. The order of the argument matters: the scores leave two candidates, and the meaning of the groups chooses between them.

If the two curves disagree clearly, give the silhouette more weight, because it measures separation too. If all scores are low, your data may have no clear groups at all. Then another feature helps more than another K.

## Too many groups can hide an attack

More groups look like finer detection. The lab data shows the opposite. Take the 150 connections with the largest distance to their centroid, and count the attacks among them. With 4 groups there are 63 of 90. With 9 groups there are only 52.

The reason is one small group. At K=9, 24 of the 30 exfiltrations get a centroid of their own. They now lie close to it, so their distance is small and they look normal. Attacks should stay outliers. A model with too many groups starts to describe them.

> **Security angle:** When a behaviour product reports "we learned 200 profiles", ask how the number was chosen and who has looked at the small ones. A profile with few members and odd values may be an intruder that the baseline has already accepted.

<!-- keeps the two boxes apart -->

> **Takeaway:** Inertia shows where more groups stop helping, silhouette shows where groups are cleanest. Take the smallest K whose groups you can name.
