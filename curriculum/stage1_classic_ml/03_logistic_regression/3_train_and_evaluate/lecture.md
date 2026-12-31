# Train and Evaluate

You have 1,000 URLs with eight numbers each. Now the model learns how much each number counts, and then it has to prove itself on 200 URLs it has never seen. The result is not one score but four kinds of outcome, and in security they do not cost the same.

## Why the numbers are scaled first

`url_length` runs from 10 to over 150. `has_at_symbol` is 0 or 1. Train on these raw numbers and the weights come out in different units: 0.07 for each character of length, 1.90 for an IP address. You might conclude that length hardly matters. In truth it is the strongest feature.

`StandardScaler` puts all features on one scale. It subtracts the average and divides by the spread, so every column has mean 0 and standard deviation 1:

```python
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # learns mean and spread, then scales
X_test_scaled  = scaler.transform(X_test)       # uses the values from the training data
```

The last line calls `transform`, not `fit_transform`. The test set stands for tomorrow's URLs. If its average flows into the preparation, the test is no longer honest. This mistake is called **data leakage**, and the lesson Feature Engineering in stage 2 returns to it.

Scaling does not make this model more accurate: 0.895 with it, 0.890 without, a difference of one URL. But training finishes after 8 rounds instead of 135, and the weights can be compared.

## What the weights tell you

A positive weight pushes towards phishing, a negative one towards legitimate. In the picture, a longer bar is a stronger push.

<div class="lecture-visual"><img src="/static/lecture_assets/logreg_coefficients.png" alt="Bar chart of the eight weights. URL length is the longest bar, followed by path length, dots, hyphens, subdomains, IP address and @ sign. Only uses_https points the other way."><div class="vis-caption">The eight weights of the lab model on scaled features. Length leads with 1.78. HTTPS is the only feature that speaks for a legitimate URL.</div></div>

This is why logistic regression stays popular in security: you can explain an alert. One legitimate URL in the test set gets a probability of 0.99. Its largest pushes come from two hyphens (+1.19), an @ sign (+1.09) and three subdomains (+1.01). An analyst who sees this list understands the false alarm in seconds.

## Four outcomes, not one score

The confusion matrix sorts the 200 test URLs by truth and by answer. Rows are what really happened, columns are what the model said.

| | Model says legitimate | Model says phishing |
|:--|:--|:--|
| **Really legitimate** | 88 left alone (TN) | 12 false alarms (FP) |
| **Really phishing** | 9 missed (FN) | 91 caught (TP) |

Two questions follow from it:

- How much of the phishing do you catch? 91 of 100, so **recall** is 0.91.
- How many of your alerts are real? 91 of 103, so **precision** is 0.88.

The report of scikit-learn also shows **F1**, a single number that is only high when both are high (0.90 here), and **accuracy**, the share of all correct answers (0.895). Accuracy is fair in this data set because the classes are equal in size. When one URL in a thousand is phishing, a model that never raises an alert has an accuracy of 99.9%. The lesson Model Evaluation goes deeper into all of these.

## Which mistake costs more

Both mistakes have a price. A false alarm takes a few minutes of an analyst's time, or annoys a user who cannot open a page. A missed phishing URL can end in stolen credentials. For a mail filter the 9 are therefore usually worse than the 12. For a rule that blocks business traffic on its own, it can be the other way round.

> **Security angle:** "99% detection rate" on a data sheet is recall, and it is only half of the answer. A filter that flags everything detects 100%. Ask two things back: how many false alarms at the same setting, and what share of the test data was malicious? A test with half of the URLs malicious makes precision look much better than real traffic will.

<!-- keeps the two boxes apart -->

> **Takeaway:** Never accept one number for a detector. Ask how many attacks it misses and how many of its alerts are false, measured on data it has not seen.
