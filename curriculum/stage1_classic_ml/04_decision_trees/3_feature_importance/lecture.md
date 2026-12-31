# Feature Importance

Your sensor collects six values for every connection. Which ones does the detector really need? Each field costs bandwidth, storage and processing time. A trained tree can tell you which features did the work, and a second training run tells you what happens without the others.

## Where the number comes from

Every question in a tree lowers the impurity of the group it splits. Add up these drops for each feature, weighted by the number of connections that passed through the box. Then scale the sums so that all features together give 1. The result is stored in the trained model:

```python
importances = model.feature_importances_   # one value per feature, sum 1.0
```

The technical name is **mean decrease in impurity** (MDI). A question near the root moves many connections, so its feature usually collects a high value. For the lab's tree the ranking is clear:

<div class="lecture-visual"><img src="/static/lecture_assets/dt_feature_importance.png" alt="Bar chart of feature importance in the lab tree: connection_rate 0.373, unique_dest_ports 0.314, bytes_sent 0.251, duration_seconds 0.062, the other two 0."><div class="vis-caption">The importances of the lab tree with depth 4. Three features account for 94% of the total; two were never used for a question.</div></div>

## Does the ranking make sense?

Always hold the ranking against what you know about networks. Here it fits:

| Feature | Importance | What it separates |
|:--|--:|:--|
| `connection_rate` | 0.373 | floods; about 85 connections per second on average, the others 13 to 26 |
| `unique_dest_ports` | 0.314 | port scans; about 14 ports, the others 3 to 4 |
| `bytes_sent` | 0.251 | data theft; nearly three times the bytes of benign traffic |
| `duration_seconds` | 0.062 | long transfers; rate and bytes already show most of this |
| `failed_connections` | 0.000 | nothing in this tree |
| `bytes_received` | 0.000 | nothing in this tree |

If a ranking surprises you, find out why before you trust the model. A feature that is far too good is often a leak: a field that already contains the answer, such as the name of the rule that raised the alert.

## Zero does not mean useless

Port scans in the lab average 4.0 failed connections, benign traffic only 1.1. That is a real signal, and yet the importance is zero. The tree asks about ports first, and after that question failed connections add nothing. The feature is **redundant**, not empty.

The same effect works at the top. Remove `connection_rate`, the strongest feature, and train again. Test accuracy stays at 86%, because `bytes_sent` and `duration_seconds` take over. So importance answers "what did this tree use?" and not "what would I lose without it?" The second question needs a second training run.

Three more things the number does not tell you: whether high or low values are suspicious, whether another model would rank the same way, and whether the feature causes anything. It also tends to favour features with many different values, because they offer more places to cut.

## Fewer features, almost the same result

So try it. The lab keeps the three strongest features, trains again and compares:

<div class="lecture-visual"><img src="/static/lecture_assets/dt_top3_comparison.png" alt="Two bars of test accuracy: 85.8% for the model with six features, 85.3% for the model with the three strongest."><div class="vis-caption">Same training and test rows, two trees. Half of the features cost 0.5 percentage points, which is 2 of the 400 test connections.</div></div>

Halving the number of fields for half a point is a good trade on a small sensor. In a large data centre it may not be. There is no fixed limit; decide with the cost of a missed attack in mind, and measure on data the model has not seen.

> **Security angle:** A customer asks: "Which logs do we have to send you?" Importance gives a first answer from their own data, and a smaller set is also less personal data to store. But a detector that leans on one field has a single point of failure. A scanner that slows down (nmap has timing modes for this) changes `connection_rate` at once. Keep at least one second signal for each attack.

<!-- -->

> **Takeaway:** Importance shows what one tree relied on, not what the data is worth. Before you drop a feature, train without it and compare.
