# Train, Validation, Test

You try twenty versions of a detector and keep the one with the best score. How good is it on new traffic? Probably a little worse than that score says, because part of the winner's lead was luck. The remedy is a third set of data that no decision has ever touched.

## Why two sets are not enough

One split into training and test data is enough as long as there is nothing to choose. But a decision tree has a setting called `max_depth`: how many questions it may ask in a row. You fix it before the training starts. Such a setting is a **hyperparameter**, and somebody has to pick its value.

The natural way is to try several depths and compare them on data the tree has not seen. From that moment on, this data is no longer neutral. You did not train on it, but you used it to choose.

An extreme case shows the effect. Let 1,000 detectors toss a coin for each of 100 alerts. Every one of them is right about 50 times on average, but the best of the 1,000 reaches about 66. On the next 100 alerts it falls back to about 50. Nothing about it was ever good. It was selected.

## Three sets with three jobs

The lab cuts its 2,000 connections into three parts. The picture shows their sizes and jobs.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_three_way_split.png" alt="One bar cut into three parts: train 60% with 1,200 samples to fit the model, validation 20% with 400 samples to tune the settings, test 20% with 400 samples for the final evaluation only">
  <div class="vis-caption">The split of the lab. Each part has one job, and the job of the test set comes last.</div>
</div>

scikit-learn has no function for three parts, so you call `train_test_split` twice:

```python
X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.25, random_state=42, stratify=y_temp)
```

The second call takes 25% of the remaining 80%, which is 20% of everything. The option `stratify=y` keeps the share of attacks equal in all parts. Without it, a rare attack type could land in one part only.

## What the validation set shows you

In the lesson Decision Trees you saw that a deep tree can memorise. The validation set makes this visible. In the picture, watch the distance between the two lines.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_overfit_curve.png" alt="Accuracy for tree depths 1 to 20. The training line rises from 0.767 to 1.000. The validation line peaks at 0.863 at depth 5 and falls back to 0.787 at depth 20. The gap at depth 20 is 0.21">
  <div class="vis-caption">Results of the lab. Training accuracy never stops rising. Validation accuracy peaks at depth 5 and ends where it began.</div>
</div>

A growing gap between the two lines is **overfitting**. It is 0.019 at depth 5, 0.126 at depth 10 and 0.213 at depth 20. The lab data invites it: benign and attack traffic overlap, and about 10% of the labels are wrong. A deep tree keeps splitting until it has learned those wrong labels too.

So depth 5 wins with 0.863. Now, and only now, you open the test set. The same tree scores 0.848 there. Nothing broke: 0.863 was the score of a winner, 0.848 is the score you report.

## When the validation set wears out

Every comparison uses the validation set a little. Twenty depths do little harm. Thousands of combinations tried by a script are another matter: some will fit those 400 rows by chance. Two habits help. Average over several validation sets, which is the subject of K-Fold Cross-Validation. And keep the test set closed until all choices are made, however tempting a quick look is.

> **Security angle:** The same thing happens in a proof of concept. If every vendor receives the malware samples in advance, those samples become a tuning set. Keep back a second batch, best collected after the products were installed, and run it last. For your own model, let the test set hold the newest traffic. Attackers change their tools, and next week is what counts.

<!-- -->

> **Takeaway:** Learn from the training set, choose with the validation set, and report the test set. A test score counts only as long as no decision was based on it.
