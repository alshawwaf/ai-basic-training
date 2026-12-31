# Lab: Evaluate and Detect

You measure how good the line is, then turn it into a detector and test it on simulated attacks. Add each block to the same file and run the file after each step.

## Step 1: Set up the data and the model

Create a file `04_evaluate_regression.py`. It starts like the last one. First the imports and the data:

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

np.random.seed(42)
n = 500
requests_per_second = np.random.uniform(5, 200, n)
response_time_ms = 1.8 * requests_per_second + 30 + np.random.normal(0, 15, n)
df = pd.DataFrame({
    "requests_per_second": requests_per_second,
    "response_time_ms": response_time_ms
})
```

Then the split, the model and its predictions on both sets:

```python
X = df[["requests_per_second"]]
y = df["response_time_ms"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
model = LinearRegression()
model.fit(X_train, y_train)
y_pred_train = model.predict(X_train)
y_pred_test  = model.predict(X_test)
```

## Step 2: Calculate the four metrics

Work them out by hand first, then check two of them against scikit-learn:

```python
print("=" * 60)
print("TASK 1 — Regression metrics on test set")
print("=" * 60)

errors = y_test.values - y_pred_test
mse_manual  = np.mean(errors ** 2)
rmse_manual = np.sqrt(mse_manual)
mae_manual  = np.mean(np.abs(errors))
r2_manual   = 1 - np.sum(errors ** 2) / np.sum((y_test.values - y_test.mean()) ** 2)

mse_sk = mean_squared_error(y_test, y_pred_test)
mae_sk = mean_absolute_error(y_test, y_pred_test)
r2_sk  = r2_score(y_test, y_pred_test)

print(f"MSE:   {mse_manual:.1f} ms²")
print(f"RMSE:  {rmse_manual:.1f} ms")
print(f"MAE:   {mae_manual:.1f} ms")
print(f"R²:    {r2_manual:.3f}")
print(f"sklearn values match manual values: "
      f"{np.isclose(mse_manual, mse_sk) and np.isclose(r2_manual, r2_sk)}")
```

You should see 234.9 ms², 15.3 ms, 12.2 ms, 0.979 and `True`. `mean_squared_error` returns the MSE. Take the square root, or you report 235 where you mean 15.

## Step 3: Look at the residuals

A residual is the actual value minus the prediction. Large positive residuals are the slow answers, the ones a security team cares about. List the five largest:

```python
print("\n" + "=" * 60)
print("TASK 2 — Residual analysis")
print("=" * 60)
test_df = X_test.copy()
test_df['actual']    = y_test.values
test_df['predicted'] = y_pred_test
test_df['residual']  = y_test.values - y_pred_test
print(f"Mean residual: {test_df['residual'].mean():.1f} ms")
print(f"Std residual:  {test_df['residual'].std():.1f} ms")
print("Top 5 largest positive residuals:")
top5 = test_df.nlargest(5, 'residual')
print(top5.to_string(index=False))
```

The mean is 1.1 ms, close to zero compared with the spread of 15.4 ms. The first row in the list took 203.8 ms where the model expected 164.6 ms. That is 39.2 ms too slow, and still normal traffic.

## Step 4: Build the detector

σ comes from the training rows only. The 50 attacks follow the same line, plus 20 to 120 ms of extra delay:

```python
print("\n" + "=" * 60)
print("TASK 3 — Security baseline anomaly detection")
print("=" * 60)
sigma = np.std(y_train.values - y_pred_train)
alert_threshold = 3 * sigma
test_residuals  = y_test.values - y_pred_test
flagged = np.sum(test_residuals > alert_threshold)

attack_rps = np.random.uniform(5, 200, 50)
attack_ms  = (1.8 * attack_rps + 30 + np.random.normal(0, 15, 50)
              + np.random.uniform(20, 120, 50))
attack_df  = pd.DataFrame({"requests_per_second": attack_rps})
attack_residuals = attack_ms - model.predict(attack_df)
caught = np.sum(attack_residuals > alert_threshold)

print(f"Training σ:             {sigma:.1f} ms")
print(f"Alert threshold (3σ):   {alert_threshold:.1f} ms")
print(f"Normal traffic flagged: {flagged} / {len(y_test)}")
print(f"Attack traffic caught:  {caught} / {len(attack_residuals)}")
```

σ is 15.0 ms and the alarm line lies 45.0 ms above the prediction. It flags 0 of 100 normal rows and catches 34 of 50 attacks. The other 16 add so little delay that they look like noise.

## Step 5: Try other values of k

The factor 3 was a choice, not a law. Count false alarms and caught attacks for six values of k and compare the rows:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Threshold sensitivity analysis")
print("=" * 60)
print(f"{'k':>5} {'threshold':>14} {'flagged':>10} {'flag_rate':>10} {'caught':>8}")
print("-" * 51)
for k in np.arange(1.5, 4.1, 0.5):
    thresh  = k * sigma
    flagged = np.sum(test_residuals > thresh)
    rate    = flagged / len(test_residuals)
    caught  = np.sum(attack_residuals > thresh)
    print(f"{k:>5.1f} {thresh:>12.1f} ms {flagged:>8} {rate:>9.1%} {caught:>8}")
```

```text
    k      threshold    flagged  flag_rate   caught
---------------------------------------------------
  1.5         22.5 ms       13     13.0%       45
  2.0         30.0 ms        3      3.0%       42
  2.5         37.5 ms        2      2.0%       39
  3.0         45.0 ms        0      0.0%       34
  3.5         52.5 ms        0      0.0%       31
  4.0         60.0 ms        0      0.0%       28
```

`flagged` counts false alarms, `caught` counts attacks found. Which row would you choose for a team that can look at ten alarms a day?
