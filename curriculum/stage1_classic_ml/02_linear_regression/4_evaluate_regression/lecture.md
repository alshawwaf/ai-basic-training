# Evaluate Regression and Build a Security Baseline

> Back to [Lesson 1.2: Linear Regression](../README.md)

---

## What You Will Learn

- What MSE, RMSE, MAE, and R² measure and how to interpret each
- Why you need multiple metrics, not just one
- How to turn a regression model into a security anomaly detector
- How to set an alert threshold based on prediction residuals

---

## Concept: Error Metrics for Regression

> **Want to go deeper?** [Linear regression — Wikipedia](https://en.wikipedia.org/wiki/Linear_regression)

After fitting a model, you need to quantify how wrong it is. Four metrics are standard:

| Metric                                | Formula           | Units          | Interpretation                                    |
|:--------------------------------------|:------------------|:---------------|:--------------------------------------------------|
| **MSE** (Mean Squared Error)          | mean((y - ŷ)²)    | ms²            | Penalises large errors heavily; hard to interpret |
| **RMSE** (Root MSE)                   | √MSE              | ms             | Same units as target; typical error, large misses count more |
| **MAE** (Mean Absolute Error)         | mean(\|y - ŷ\|)   | ms             | Robust to outliers; typical error size            |
| **R²** (Coefficient of determination) | 1 - SS_res/SS_tot | unitless       | Fraction of variance explained; 1.0 = perfect, below 0 = worse than always predicting the mean |

**Which to use?**

- **RMSE** is the most common; directly comparable to your target's scale
- **MAE** if your data has outliers you don't want to over-penalise
- **R²** for a quick headline number. It also depends on how widely the data is spread, so read it next to RMSE
- Always report at least two metrics

**For our server model:**

- RMSE = 15.3 ms is the typical size of an error. MAE = 12.2 ms is the plain average. RMSE is larger because it weighs big misses more.
- R² = 0.979 means the model explains about 98% of response time variance

---

## Concept: Residual Analysis

A **residual** is `actual - predicted`. Examining residuals reveals:

| Residual pattern                  | Meaning                 | Action                         |
|:----------------------------------|:------------------------|:-------------------------------|
| Randomly distributed around 0     | Good fit                | None                           |
| Systematic curve (not random)     | Non-linear relationship | Try polynomial features        |
| Fan shape (variance grows with x) | Heteroscedasticity      | Transform target (log)         |
| Large individual residuals        | Outliers                | Investigate those observations |

In the security context, **large positive residuals** (actual >> predicted) are the most interesting: they mean the server is slower than expected, which could indicate an attack.

A healthy model produces residuals that are centred on zero and randomly scattered, with no curve and no fan:

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_residuals.png" alt="Left panel: histogram of training residuals shaped like a bell curve centred at zero. Right panel: scatter of residuals against predicted values showing a random cloud around the y=0 line">
  <div class="vis-caption">Real training residuals of the fitted model. Left: roughly a bell curve, centred on zero. Right: a random cloud, so no pattern is left for the model to learn.</div>
</div>

**Reading residuals — `residual = actual - predicted`**

| Sign of residual   | Position vs the regression line | What it means                                | Why you care                                                         |
|:-------------------|:--------------------------------|:---------------------------------------------|:---------------------------------------------------------------------|
| **Large positive** | well **above** the line         | server is **slower** than the model expected | possible DoS, resource exhaustion, noisy neighbour — **investigate** |
| Near zero          | sitting **on** the line         | matches the baseline                         | normal traffic                                                       |
| **Large negative** | well **below** the line         | server is **faster** than expected           | usually benign: caching, lucky retry                                 |

---

## Concept: Building a Security Baseline

Once the model is trained on normal traffic, it defines a **behavioural baseline**. The steps to turn it into an anomaly detector:

1. **Fit** the model on historical normal traffic
2. **Compute residuals** on new observations: `residual = actual - predicted`
3. **Calculate the standard deviation** of training residuals (σ)
4. **Set a threshold**: flag any observation where `residual > k * σ` (commonly k = 2 or 3)
5. **Alert** when a new observation exceeds the threshold

This is a statistical process control approach — the same idea as control charts used in manufacturing, now applied to network security. On the scatter plot, the baseline is a band around the regression line. A point above the +3σ line raises an alert:

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_security_baseline.png" alt="Scatter plot of the training data with the fitted line, a green band of plus and minus 3 sigma, an orange warning band from plus 2 to plus 3 sigma and a dashed red alert line at plus 3 sigma; three red X marks above the alert line are anomalies">
  <div class="vis-caption">The fitted line with its bands. Orange = warning. Above the dashed red line = alert. The three red X marks are made-up anomalies.</div>
</div>

**The bands around the regression line — measured in σ (standard deviations of the training residuals)**

| Distance from prediction    | Zone        | Meaning                               | Action                                            |
|:----------------------------|:------------|:--------------------------------------|:--------------------------------------------------|
| within ±2σ                  | **Normal**  | typical variation around the baseline | ignore                                            |
| ±2σ to ±3σ                  | **Warning** | unusual but not extreme               | log, watch                                        |
| beyond +3σ (above the line) | **Alert**   | server far slower than predicted      | possible DoS / resource exhaustion — page on-call |
| beyond −3σ (below the line) | rare        | server far faster than predicted      | almost always benign (cache hit)                  |

The asymmetry matters — for response times, the *upper* tail is the one to watch. A detector that fires on `residual > 3σ` follows exactly the same logic as a control chart in manufacturing quality control.

---

## Concept: Why 3σ?

Under a normal distribution, only 0.3% of observations naturally fall beyond 3 standard deviations, counting both sides. Our detector looks only at the upper side, which is half of that: for every 1000 legitimate observations, you would expect 1 or 2 false alarms. In the lab, 0 of the 100 normal test rows cross the 3σ line. Lowering the threshold (e.g., 2σ) catches anomalies earlier but produces more false positives. Raising it (4σ) reduces false alarms but misses more subtle attacks: in the lab, 3σ catches 34 of 50 simulated attacks and 4σ only 28. Tuning this threshold is the core of anomaly-based detection.

---

## What Each Task Asks You to Do

### Task 1: Calculate All Four Metrics

Using `y_test` and `y_pred`, compute MSE, RMSE, MAE, and R² manually (using numpy) and then verify with sklearn's `mean_squared_error` and `r2_score`. Print all values with units.

### Task 2: Residual Analysis

Compute residuals for the test set. Print their mean and standard deviation, and identify the 5 largest positive residuals. As an extra, plot a histogram and check whether the residuals are approximately normally distributed (a good sign).

### Task 3: Build the Security Baseline

Using training residuals, compute σ (standard deviation). Set a 3σ threshold. Apply it to the test residuals, which are all normal traffic, and to 50 simulated attack measurements with 20 to 120 ms of extra delay. Print how many of each are flagged.

### Task 4 (BONUS) — Threshold Sensitivity

Vary k from 1.5 to 4.0 in steps of 0.5. For each k, print the threshold value (ms), the number of normal test observations flagged and the number of attack measurements caught. Build a small table to see the tradeoff.

---

## Expected Outputs

```text
TASK 1 — Regression metrics on test set
MSE:   234.9 ms²
RMSE:  15.3 ms
MAE:   12.2 ms
R²:    0.979

TASK 2 — Residual analysis
Mean residual: 1.1 ms
Std residual:  15.4 ms
Top 5 largest positive residuals:
 requests_per_second     actual  predicted  residual
           75.100774 203.781791 164.595286 39.186506
           95.421189 239.662127 201.535881 38.126245
          131.596009 303.702318 267.298289 36.404029
          127.373826 289.425954 259.622758 29.803196
          113.001585 260.341019 233.495382 26.845636

TASK 3 — Security baseline anomaly detection
Training σ:             15.0 ms
Alert threshold (3σ):   45.0 ms
Normal traffic flagged: 0 / 100
Attack traffic caught:  34 / 50

TASK 4 (BONUS) — Threshold sensitivity analysis
    k      threshold    flagged  flag_rate   caught
---------------------------------------------------
  1.5         22.5 ms       13     13.0%       45
  2.0         30.0 ms        3      3.0%       42
  2.5         37.5 ms        2      2.0%       39
  3.0         45.0 ms        0      0.0%       34
  3.5         52.5 ms        0      0.0%       31
  4.0         60.0 ms        0      0.0%       28
```

`flagged` counts false alarms among 100 normal measurements. `caught` counts detections among 50 simulated attacks. Lower thresholds catch more and also cry wolf more.

---

## Common Mistakes

| Mistake                                      | Consequence                            | Fix                                         |
|:---------------------------------------------|:---------------------------------------|:--------------------------------------------|
| Using `mean_squared_error` for RMSE directly | Returns MSE, not RMSE                  | Take `np.sqrt(mse)`                         |
| Computing σ on test residuals                | σ is contaminated by test set; leakage | Always compute σ on training residuals only |
| Reporting only R²                            | R² alone is misleading                 | Always report RMSE or MAE alongside R²      |
| Setting k too low (k=1)                      | About 16% of normal traffic is flagged | Use k=2 or k=3 in production                |

---

## Where next

- **Do the lab:** [Lab 4: Evaluate Regression and Build a Security Baseline](handson.md)
- **Solution script:** [solution_evaluate_regression.py](solution_evaluate_regression.py)
- **Next lesson:** [Lesson 1.3: Logistic Regression](../../03_logistic_regression/README.md)
- **Lesson index:** [Lesson 1.2: Linear Regression](../README.md)
