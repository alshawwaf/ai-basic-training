# Depth and Overfitting

A detector scores 100% on last month's alerts and disappoints in the first week of production. How can that be? It learned last month's alerts by heart. With a decision tree you can watch this happen, and one setting stops it: the depth.

## More questions, finer fields

Depth is the number of questions a connection can meet on its way down. Each extra level can double the number of fields the tree distinguishes. The picture shows what that does to a map of two features:

<div class="lecture-visual"><img src="/static/lecture_assets/dt_overfit_compare.png" alt="Three maps of the same connections cut by trees of depth 1, 6 and 15. Depth 1 has two fields, depth 6 a few large rectangles, depth 15 many thin strips."><div class="vis-caption">The same training data and three depths. These trees see only two features, so their scores are lower than those in the table below.</div></div>

At depth 1 there is one line, which is too simple for four kinds of traffic. At depth 6 the fields follow the clouds of points. At depth 15 thin strips appear around single points. Many of those points are there by chance, or carry a wrong label. The tree has no way to know that. It gives each of them a field of its own.

## Two scores tell the story

You need two scores to see the problem: one on the training data and one on test data that the tree has never seen. The lab trains 15 trees, one for each depth:

| Depth | Training | Test | Gap in points | Verdict |
|--:|--:|--:|--:|:--|
| 1 | 47.1% | 48.0% | -0.9 | too simple |
| 4 | 84.4% | 85.8% | -1.4 | good, easy to read |
| 6 | 88.4% | 87.8% | 0.7 | best on new data |
| 10 | 93.1% | 85.5% | 7.6 | starts to memorise |
| 15 | 98.3% | 81.3% | 17.0 | memorised |

When both scores are low, the model is too simple. That is **underfitting**. When the training score is high and the test score falls behind, the model has learned details that do not repeat. That is **overfitting**. The gap between the two scores is the warning sign. The small negative gaps are chance: this test set happens to be slightly easier.

<div class="lecture-visual"><img src="/static/lecture_assets/dt_depth_sweep.png" alt="Line chart of training and test accuracy for depths 1 to 15. Both rise together to about 88% at depth 6. Then the training line climbs to 98% and the test line falls to 81%."><div class="vis-caption">The depth sweep of the lab. Up to depth 6 both lines rise together. After depth 9 the test line falls while the training line keeps climbing.</div></div>

Without any limit the tree grows to depth 21 and 240 leaves. It then gets every training connection right and only 78.5% of the test connections. A tree of depth 3 does better.

## How to choose the depth

Take the depth with the best test score, not the one with the smallest gap. Depth 1 has almost no gap, and it is wrong half of the time. If several depths score about the same, take the smallest. In the lab, depths 5 to 9 lie within one point of each other, so 6 is a sensible choice and not a law of nature.

Depth is not the only brake. `min_samples_leaf=20` demands at least 20 training connections in every leaf, so a single odd row can no longer get a field of its own. On the lab data this gives 86.8%, without any depth limit.

One caution: the lab picks the depth on the test data, which flatters the result a little. The lesson Cross-Validation & Overfitting in stage 2 shows the clean way, with a third part of the data kept for such choices.

> **Security angle:** Overfitting costs you on both sides. At depth 6 the lab's tree raises an alarm on 18 of 97 benign test connections; at depth 15 it is 28. Attacks that pass as benign rise from 16 to 25 out of 303. So when a vendor quotes 99.9% detection, ask which data that was measured on, and whether the samples are newer than the training data.

<!-- -->

> **Takeaway:** A perfect score on known data proves memory, not skill. Judge a detector by traffic it has never seen, and stop its growth where that score peaks.
