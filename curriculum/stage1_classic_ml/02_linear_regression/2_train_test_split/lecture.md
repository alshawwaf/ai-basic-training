# Train / Test Split

A student who learns the answers of a practice paper by heart scores 100% on that paper. The score says nothing about the real exam. A model can do the same with its training data. So you hide part of the data, train on the rest, and score the model only on rows it has never seen.

## Why a perfect score can be worthless

Imagine a model that stores all its training rows. Asked for a response time, it looks up the stored row with the closest load and repeats that value. On its own training data its error is 0 ms, because it finds every row again.

New rows are a different matter. On 100 rows it has never seen, this memorising model is off by about 22 ms. The straight line is off by only 15 ms, both on old and on new rows. The model with the perfect score is the worse one, and only the hidden rows show it.

A model that learned the noise of its training rows together with the pattern is **overfitting**. You find it by comparing two scores. If the model does much better on the training rows than on the hidden rows, it has memorised.

## How the split works

One call shuffles the 500 rows and deals them into two groups: 400 rows for training, 100 rows for the test.

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,      # 20% of the rows become the test set
    random_state=42,    # the same shuffle on every run
)
```

`X` holds the load, `y` the response time. The number 42 has no meaning of its own. Any fixed number makes the shuffle repeatable, so a colleague gets the same rows and the same scores. In the picture, both groups cover the full range of loads. That is what the shuffle is for.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_train_test_split.png" alt="Scatter plot of the 500 rows in two colours: 400 small round training points and 100 test diamonds, spread over the same range of load">
  <div class="vis-caption">The split of the lab. The diamonds are the 100 test rows. The model never sees them while it learns.</div>
</div>

In the lab the line explains 98.0% of the variation in the training rows and 97.9% in the test rows. This score is called R², and 1.0 would be perfect. The tiny gap is good news: two numbers cannot memorise 400 rows.

A random shuffle is not always right. Logs have an order in time, and in production a model always predicts the future from the past. For such data, sort the rows by time and set `shuffle=False`. The model then trains on the older rows and is tested on the newest ones.

## When test data leaks into training

The test only counts if the test rows stay unknown. Information that slips from them into the training is called **data leakage**. It makes the score look better than the truth.

| Leak | Example | Remedy |
|:--|:--|:--|
| Rows | The model is fitted on all 500 rows | Split first |
| Statistics | Averages are computed before the split | Compute them on training rows only |
| Time | Next week's logs help to predict this week | Split by date |
| Label | A column gives the answer away | Check how each column came about |

Not all leaks are equally bad. In a test with the phishing data of the next lesson, averages from all rows changed nothing. One extra column that repeated the correct answer in 99% of the rows was a disaster. The model scored 99%. With that column empty, as it would be on live traffic, about 66% remained. Without the column, an honest model reached 89.5%.

> **Security angle:** Label leaks are common in security data, because the evidence is often collected after the verdict. A column such as "ticket closed as malicious" or "quarantine folder" does not exist at the moment a new file arrives. A malware detector trained on it looks brilliant in the lab and fails at the customer. When a vendor quotes 99.9% detection, ask two questions. Were the test samples newer than the training samples? And was every feature available before the verdict?

<!-- keeps the two boxes apart -->

> **Takeaway:** A score on training data shows what a model remembers. Only data it has never seen shows what it has learned.
