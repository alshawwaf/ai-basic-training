# Validation Curve

How deep should the tree be? One set of 400 rows said depth 5. But one set can be lucky, as the fold scores have shown. A validation curve gives every candidate five exams and draws the result, so you see not only the winner but also how clear the victory is.

## One call instead of two loops

A **validation curve** shows how the scores change while one setting moves and everything else stays the same. For twenty depths and five folds, that means 100 trained trees. scikit-learn runs both loops for you:

```python
train_scores, val_scores = validation_curve(
    DecisionTreeClassifier(random_state=42),
    X_train, y_train,
    param_name='max_depth', param_range=np.arange(1, 21),
    cv=5, scoring='accuracy')
val_mean = val_scores.mean(axis=1)    # one mean per depth
```

Both results are tables with 20 rows, one for each depth, and 5 columns, one for each fold. That is why the mean is taken along `axis=1`. With `axis=0` you would average over the depths, which says nothing.

## How to read the three regions

In the picture, start at the left and watch where the two lines part.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_three_regions.png" alt="Training and validation accuracy for depths 1 to 20 with three marked regions: underfit at depths 1 and 2, sweet spot at depths 3 to 7, overfit from depth 8. Validation peaks at 0.838 at depth 6 and falls to 0.762">
  <div class="vis-caption">The curve of the lab. Left: too simple. Middle: a flat top. Right: training keeps rising while validation falls.</div>
</div>

At depth 1 both scores are low, 0.783 and 0.777: high bias. Between depths 3 and 7 the validation score forms a flat top between 0.831 and 0.838. From depth 8 on it falls, down to 0.762 at depth 20, while training climbs to 0.996: high variance. At depth 15 the tree is back at 0.777, no better than a single question.

## From the peak to a choice

The highest point is depth 6 with 0.838. Is it the best choice? Look at its neighbours first.

| Depth | Validation | Spread of the folds |
|:--|--:|--:|
| 3 | 0.832 | 0.005 |
| 4 | 0.834 | 0.007 |
| 5 | 0.837 | 0.015 |
| 6 | 0.838 | 0.019 |

Depth 3 is less than one point behind. The five scores at depth 6 differ among themselves by far more. The curve cannot separate these four depths. In that case, take the simplest one.

A common rule of thumb does this with a number: divide the spread of the winner by the square root of the number of folds, and accept the simplest model within that distance of the peak. Here the distance is about 0.009, and depth 3 passes.

A tree of depth 3 has at most 8 leaves. An analyst can read it and explain every alarm. For less than one point of accuracy, that is a good trade.

## Why a forest has no right-hand cliff

Now sweep the number of trees in a random forest instead of the depth. This curve has a different shape.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_rf_validation_curve.png" alt="Accuracy of a random forest with 10 to 200 trees. Training reaches 1.000 at 75 trees. Validation rises from 0.856 with 10 trees to 0.866 with 25 and stays near 0.868">
  <div class="vis-caption">The forest of the lab. Validation rises, then stays level. More trees cost computing time, not accuracy.</div>
</div>

Ten trees reach 0.856, 25 trees 0.866, and 200 trees 0.868. The forest beats the best single tree by three points. Its training score is 1.000, so the gap is wide, and still nothing is wrong. Judge a model by the height of the validation line. The gap only tells you where to look.

> **Security angle:** `scoring='accuracy'` suits the lab, because half of its connections are attacks. In production, attacks may be one connection in a thousand. Then a model that never raises an alarm is right 99.9% of the time, and the curve is flat and useless. Sweep with `scoring='recall'` or `scoring='average_precision'` instead, and check the false alarms at the value you choose. Keep the finished chart with the model: it answers the auditor who asks why this setting was chosen.

<!-- -->

> **Takeaway:** Do not pick the highest point, pick the simplest value that keeps up with it. And if the curve is flat, spend your time on better data instead.
