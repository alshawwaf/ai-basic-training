# Tune the Forest

How many trees does a malware detector need? Extra trees hardly ever lower the score, but every file must visit every tree. The best size is the smallest one that is nearly as good as the largest.

## More trees help quickly, then hardly at all

The first trees bring the most. One tree scores 0.733 in this lab, ten trees 0.817 and fifty 0.842. After that the curve is flat.

| Step | Gain in test accuracy | Work per file |
|:--|--:|--:|
| 1 to 10 trees | 8.4 points | 10 times |
| 10 to 50 trees | 2.5 points | 5 times |
| 50 to 100 trees | 0.2 points | 2 times |
| 100 to 500 trees | 0.1 points | 5 times |

The point where the curve goes flat is called the **elbow**. The lab uses a clear rule: the smallest forest that stays within 0.5 points of the best score. By test accuracy, that is 50 trees.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_learning_curve.png" alt="Line chart of test accuracy against the number of trees: 0.733 at 1, 0.792 at 5, 0.817 at 10, 0.838 at 25, 0.842 at 50, 0.844 at 100 and 200, 0.845 at 500. The elbow is marked at 50.">
  <div class="vis-caption">Test accuracy in the lab, with the number of trees on a stretched scale. Everything to the right of the elbow costs time and gains less than 0.5 points.</div>
</div>

A random forest does not overfit because you add trees. A bigger forest only gives a steadier vote. That is why the number of trees is the easiest setting to choose.

## Why 100 is a good default

At 50 trees luck still counts. Twenty forests that differ only in their seed score between 0.837 and 0.846. At 100 trees the range is 0.841 to 0.846. The step from 50 to 100 buys a result you can repeat.

There is a second reason. The test set should judge the finished model, not choose its settings. The out-of-bag (OOB) score can choose instead, and by that score the elbow is at 100 trees. OOB needs more trees, because only about a third of them may judge each file. The lesson Cross-Validation & Overfitting shows the clean way to choose settings in general.

## Fewer features make the trees differ

The second dial is `max_features`, the number of features offered at each cut. It balances two things: how good each tree is, and how much the trees differ.

| `max_features` | One tree alone | Forest, OOB score | What happens |
|:--|--:|--:|:--|
| 1 | 0.708 | 0.834 | Each tree is weaker |
| 2 (`'sqrt'`) | 0.721 | 0.837 | Good balance, the default |
| 3 | 0.722 | 0.839 | Best score, by a hair |
| `None`, all 7 | 0.722 | 0.834 | The trees are too much alike |

The whole table spans half a point, and going from 1 tree to 50 gained eleven. Spend your time on better data and features first.

## Read time and score together

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_time_vs_accuracy.png" alt="Dot chart of training time on one core against test accuracy for 1 to 500 trees. Accuracy climbs steeply up to 50 trees at about one second. 500 trees take about ten seconds for nearly the same accuracy.">
  <div class="vis-caption">Training time on one processor core against accuracy. Your seconds will differ, the shape will not. Look for the first dot on the flat part.</div>
</div>

Training happens once in a while. Scanning happens for every file, and there the same rule holds: five times the trees, five times the work.

> **Security angle:** Ask where the forest will run. In the traffic path of a gateway, a user waits for each verdict. A small forest that answers in time beats a large one that is skipped under load. For a nightly check of an archive, 500 trees harm nobody. The right size follows from the place, and the OOB curve shows what the smaller forest costs in accuracy.

<!-- -->

> **Takeaway:** Add trees until the score stops moving, then stop. In this lab 100 trees are as good as 500, at a fifth of the work.
