# Feature Impact

You have built new columns from the log. Which of them earn their place? A correlation gives a hint, but the answer comes from an experiment: train the same model with and without a feature, and compare the scores on data it has not seen.

## Start from the right baseline

In the test data, 277 of 400 connections are allowed. A model that always says ALLOW is right in 69.3% of the cases and catches nothing. Every score has to be read against that, and accuracy alone is not enough. The last two columns count what an analyst cares about.

| Features | Accuracy | Blocked found (of 123) | False alarms |
|:--|--:|--:|--:|
| None, always ALLOW | 0.693 | 0 | 0 |
| Five raw number columns, no protocol | 0.760 | 40 | 13 |
| Six engineered features | 0.868 | 94 | 24 |

The model is the same logistic regression each time. The engineered table holds one column more than the raw one, and it finds more than twice as many of the blocked connections. A stronger algorithm does not make up for that: a random forest, the subject of the next lesson, reaches about 0.78 on the raw columns.

## Take one away and see what breaks

To measure a single feature, remove it from the full set and train again. This is called an **ablation**. The larger the drop, the less the other columns can replace it.

| Removed from the six | Accuracy | Change |
|:--|--:|--:|
| Protocol columns | 0.805 | -0.063 |
| `port_risk_score` | 0.820 | -0.048 |
| `bytes_ratio` | 0.850 | -0.018 |
| `packet_rate` | 0.853 | -0.015 |
| `bytes_per_second` | 0.860 | -0.008 |

The two features that hold knowledge, the protocol and the port, matter most. `bytes_per_second` matters least, although its correlation of 0.32 looked good. `packet_rate` and `bytes_ratio` already tell much of the same story. A feature is only worth what it adds to the others.

Do not read too much into small steps. The test set has 400 rows, so one connection is worth 0.0025. A change of 0.008 means three connections, and another split of the data could turn it around. The lesson Cross-Validation & Overfitting shows how to measure this properly.

## Each feature is a claim about attacks

Adding every column you can think of is tempting. Each one costs something: it must be computed for live traffic, it can break, and a useless one gives the model chance patterns to learn. So write down the claim before you add a feature, for example "attackers send more than they receive". Then test it.

Drop a feature when:

- it hardly ever changes its value
- it is nearly a copy of another one
- the score stays the same without it
- you cannot get it at the moment of the decision

Using all ten number columns and the protocol gives 0.885 in the lab, a bit more than the six. Whether seven more connections out of 400 justify six more columns to maintain is a decision, not a calculation.

> **Security angle:** All features here describe one connection. Many attacks only show up across several. A port scan is a hundred harmless rows from one address. The feature that finds it counts over time: "how many different targets did this source contact in the last hour?" Another compares a source with its own past: "is this far more than it usually sends?" When you compare detection products, ask whether they keep such a history.

<!-- -->

> **Takeaway:** Work on the features before you work on the algorithm. In the lab, the same model goes from 40 to 94 blocked connections found, out of 123.
