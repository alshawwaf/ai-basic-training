# The Scaling Problem

`bytes_per_second` runs up to 89,627 in the lab. `port_risk_score` runs from 1 to 5. If a model adds both up, the first decides everything and the second disappears. Scaling puts all columns on a comparable range, so that size alone no longer counts as importance.

## Which models need it

The k-nearest neighbours model (KNN) labels a connection by looking at the most similar ones it has stored. Similar means a small distance over all columns. A difference of 4 in the port score is the whole range from HTTPS to RDP. Next to a difference of 5,000 bytes per second it vanishes.

| Model on the six features | Unscaled | Scaled |
|:--|--:|--:|
| KNN | 0.677 | 0.863 |
| Logistic regression | 0.865 | 0.868 |
| Always answering ALLOW | 0.693 | 0.693 |

Without scaling, KNN is worse than no model at all. Logistic regression learns one weight per column and can make up for different units, so it hardly changes here. Scale it anyway: training runs more smoothly and the weights become comparable. Decision trees ask about one column at a time and need no scaling.

## Two common scalers

| Scaler | What it does | Result |
|:--|:--|:--|
| `StandardScaler` | Subtracts the mean, divides by the standard deviation | Mean 0, spread 1, no fixed limits |
| `MinMaxScaler` | Subtracts the minimum, divides by the range | 0 to 1 on the training data |

The picture shows the same column three times. The shape does not change, only the numbers on the axis do.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_scaler_compare.png" alt="Three histograms of bytes_per_second with the same shape: raw values up to 89,627, StandardScaler from -0.9 to 15.6, MinMaxScaler from 0 to 1. Most rows sit at the low end in all three."><div class="vis-caption">Scaling does not remove the long tail. Half of all rows lie below 0.039 after <code>MinMaxScaler</code>, because one fast connection sets the top end.</div></div>

One extreme value makes this worse. In the lab one row gets 5,000,000 bytes per second. `MinMaxScaler` gives it 1.0 and presses all other rows into 0 to 0.018. `StandardScaler` presses them into -0.066 to 0.650 and puts the outlier at 39.95, where it still stands out. Neither is immune. When a few giants rule the column, take the logarithm first or use `RobustScaler`, which works with the median.

## Learn the scale from the training rows only

A scaler learns something: the mean and the spread. If the test rows take part, the model has seen a little of its own exam. So `fit` belongs to the training data, and the test data only gets `transform`.

```python
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # learns mean and spread
X_test_scaled = scaler.transform(X_test)        # uses the same ones
```

<div class="lecture-visual"><img src="/static/lecture_assets/fe_scaler_leakage.png" alt="Two diagrams. Correct: the scaler learns from the training data only and scales both parts. Wrong: the scaler learns from training and test data together."><div class="vis-caption">In the correct version the test data stays unseen until the end. In the wrong one it has already shaped the scale, so the score is no longer a fair test.</div></div>

In the lab this mistake would not change the score, because 2,000 similar rows give nearly the same mean either way. With little data, or when the test period holds a new kind of traffic, it does. The habit costs nothing, so keep it.

> **Security angle:** Outliers in network data are often the interesting rows: a backup job, or data on its way out. Do not delete them to make a chart look better. And remember that live traffic can exceed everything in the training data. `MinMaxScaler` then returns values above 1, which tells you that something new has happened.

<!-- -->

> **Takeaway:** Scale whenever a model compares columns, learn the scale from the training data only, and check first whether one extreme value sets the range.
