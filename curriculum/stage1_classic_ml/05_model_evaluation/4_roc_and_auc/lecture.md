# ROC Curve and AUC

Two vendors show you their results, each at a threshold they picked themselves. Is one model better, or is it only set differently? The ROC curve answers this. It shows a model at every threshold at once, so you compare the models and not their settings. AUC is the area below that curve, one number for the whole picture.

## From one threshold to a curve

Pick a threshold and count two shares. The **true positive rate** is the share of attacks caught, which you know as recall. The **false positive rate** is the share of benign events that raise an alert. The two shares give one point: false alarms to the right, catches upwards.

Now lower the threshold bit by bit. Every step adds alerts, so the point moves up when it catches an attack and to the right when it raises a false alarm. Its path is the curve. In the picture, find the red point first. It is the usual threshold of 0.5.

<div class="lecture-visual"><img src="/static/lecture_assets/me_roc_single.png" alt="ROC curve of the logistic regression. It rises steeply at the left edge and then runs along the top. A red point marks the threshold 0.5 at a false positive rate of 0.003 and a true positive rate of 0.770. The area below is 0.983."><div class="vis-caption">The logistic regression of the lab. The upper left corner would be perfect: every attack and no false alarm. The dashed diagonal is what guessing gives.</div></div>

The start at the bottom left is a detector that never alerts. The end at the top right alerts on everything. In between, a good model climbs far before it moves to the right.

## What AUC tells you

AUC has a meaning you can say aloud. Draw one attack and one benign event at random. AUC is the chance that the model gives the attack the higher score. For the logistic regression it is 0.983, so it ranks about 98 of 100 such pairs correctly. Guessing gives 0.5.

You need the scores for this, not the finished yes or no answers:

```python
scores = model.predict_proba(X_test)[:, 1]    # P(attack), not 0 or 1
fpr, tpr, thresholds = roc_curve(y_test, scores)
auc = roc_auc_score(y_test, scores)
```

Two things make AUC useful. It needs no threshold, and it does not reward doing nothing. The model that always says "benign" has an accuracy of 0.950 but an AUC of 0.500.

## Compare the curves, not only the number

Put several models on one plot and the higher curve is the better one, as long as the curves do not cross. In the picture, look at the upper left. The regression and the tree run close together there, and further right they part.

<div class="lecture-visual"><img src="/static/lecture_assets/me_roc_compare.png" alt="ROC curves of three models. The dummy follows the diagonal with AUC 0.500, the decision tree has AUC 0.938, the logistic regression comes closest to the upper left corner with AUC 0.983."><div class="vis-caption">The three models of the lab. The tree has long straight lines, because it gives only a few different scores and so offers only a few thresholds.</div></div>

The regression wins on area, 0.983 against 0.938. But you never run a model on the whole curve. You run it at one point, and in security that point lies near the left edge. Look only there, and the order can change:

| False alarms allowed, of 1,900 benign events | Regression catches | Tree catches |
|--:|--:|--:|
| 6 | **78** | 76 |
| 11 | 78 | **81** |
| 19 | **83** | 81 |
| 95 | **94** | 88 |

With 11 false alarms allowed, the tree is ahead. The lead is only three attacks out of 100, so it may be luck. The lesson stands all the same: compare at the false alarm rate you can afford.

## A small rate can be a large queue

The lab also looks for the point closest to the upper left corner. It lies at the threshold 0.086, with 94% of the attacks caught and a false positive rate of 3.3%. That sounds like an excellent deal.

Take it to a network with 1,000,000 events a day and 1,000 attacks. You catch 940 of them. But 3.3% of 999,000 benign events is about 32,600 false alarms, and fewer than 3 alerts in 100 are real. The curve cannot show this, because neither axis knows how rare the attacks are. So choose a model with ROC, then check the precision at the attack rate you expect.

> **Security angle:** When a vendor quotes an AUC, ask for one more figure: how many attacks are caught at a false positive rate of 0.1%? On a million benign events that still means 1,000 false alarms a day. That narrow strip at the left edge is the part of the curve where a SOC works. A high AUC can hide a weak start there.

<!-- keeps the two boxes apart -->

> **Takeaway:** AUC says how well a model ranks attacks above normal traffic. It does not say how it performs at your threshold. Compare models where you will run them.
