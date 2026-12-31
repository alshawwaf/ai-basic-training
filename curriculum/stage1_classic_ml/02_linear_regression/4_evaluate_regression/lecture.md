# Evaluate and Detect

The line is fitted. Two questions remain: how good is it, and what can it do for a security team? The answer to the first, the size of its usual misses, also answers the second. A measurement that misses by far more than usual is an alarm.

## Four ways to say how wrong the model is

Each metric sums up the 100 misses on the test rows in one number.

| Metric | In the lab | What it tells you |
|:--|--:|:--|
| MSE | 234.9 ms² | The average squared miss; what `fit()` minimises |
| RMSE | 15.3 ms | The root of MSE: a typical miss, large ones count more |
| MAE | 12.2 ms | The plain average miss |
| R² | 0.979 | The share of the variation the line explains |

RMSE and MAE are in milliseconds, so you can judge them. Is a miss of 15 ms acceptable when responses take 20 to 400 ms? For a baseline, yes. When RMSE is much larger than MAE, a few big misses are hiding in the data.

R² has no unit: 1.0 is perfect, and 0 is no better than always guessing the average, and below 0 is worse. It has a trap. If you widen the load to 5 to 2,000 requests per second, R² climbs from 0.979 to 0.9998, yet the typical miss stays at 15.3 ms. The model did not improve; only the range grew. So report R² together with RMSE or MAE.

## What the misses look like

A good model leaves only noise behind. Its residuals (actual minus predicted) spread evenly around zero, without any shape. The two plots below show exactly that.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_residuals.png" alt="Left: a histogram of the training residuals, a bell shape centred on zero. Right: the residuals plotted against the predictions, an even cloud around the zero line">
  <div class="vis-caption">Residuals of the 400 training rows. Left: a bell shape around zero. Right: an even cloud, so nothing is left for the line to learn.</div>
</div>

A shape in the right plot is a message. A curve means that a straight line is the wrong model. A fan that opens to the right means that the misses grow with the load. A single point far outside deserves a look by a human.

## From a line to an alarm

The spread of the residuals has a name, the **standard deviation**, written σ (sigma). On the training rows it is 15.0 ms. Now you can build a detector in three steps:

1. Fit the line on normal traffic.
2. Measure σ on the training residuals.
3. Raise an alarm when a new measurement lies more than k × σ above the line.

With k = 3 the alarm line runs 45 ms above the prediction. In the picture, the made-up attacks above that line stand out at once.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_security_baseline.png" alt="The training data with the fitted line, a green band around it, a gold strip from 2 to 3 sigma and a dashed alarm line 45 ms above it; three crosses lie above the alarm line">
  <div class="vis-caption">The green band holds normal traffic, the gold strip runs from 2σ to 3σ. The dashed line is the alarm. The three crosses are invented attacks, drawn to show the idea.</div>
</div>

Only slow responses count. An unusually fast answer is far below the line, but it is rarely an attack. More often it comes from a cache.

## Choosing k is a business decision

The lab tests the detector on 100 normal measurements and on 50 simulated attacks that add 20 to 120 ms of delay.

| k | Alarm above the line | False alarms (of 100) | Attacks caught (of 50) |
|--:|--:|--:|--:|
| 1.5 | 22.5 ms | 13 | 45 |
| 2.0 | 30.0 ms | 3 | 42 |
| 3.0 | 45.0 ms | 0 | 34 |
| 4.0 | 60.0 ms | 0 | 28 |

Every row is a compromise. A low k catches mild attacks and buries the team in false alarms. A high k is quiet and misses more. With bell-shaped noise, about 1 or 2 in 1,000 normal measurements cross the 3σ line. At one measurement a minute, that is about two false alarms a day.

> **Security angle:** Network behaviour analysis and many SIEM rules work on this principle: learn normal, measure the spread, alarm beyond a limit. So ask what "normal" was learned from. If an attacker was already active during the learning period, the attack is part of the baseline and σ is too large. A patient attacker can also raise the load slowly, week by week, so that a baseline that keeps learning follows along. Retrain on reviewed data, and keep a fixed upper limit as a second line of defence.

<!-- keeps the two boxes apart -->

> **Takeaway:** RMSE says how far off the model usually is. An alarm is a miss that is far larger than usual, and k decides how many false alarms you accept for each attack you catch.
