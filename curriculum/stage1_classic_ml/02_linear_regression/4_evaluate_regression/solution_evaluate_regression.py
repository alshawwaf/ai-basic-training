import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# A Windows pipe cannot write "σ" in its default encoding, so print UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Rebuild dataset, split, train, and generate predictions (same as previous exercises)
np.random.seed(42)
n = 500
requests_per_second = np.random.uniform(5, 200, n)
response_time_ms = 1.8 * requests_per_second + 30 + np.random.normal(0, 15, n)
df = pd.DataFrame({
    "requests_per_second": requests_per_second,
    "response_time_ms": response_time_ms
})
X = df[["requests_per_second"]]
y = df["response_time_ms"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
model = LinearRegression()
model.fit(X_train, y_train)
# We need predictions on both sets: train (for baseline) and test (for evaluation)
y_pred_train = model.predict(X_train)
y_pred_test  = model.predict(X_test)

print("=" * 60)
print("TASK 1 — Regression metrics on test set")
print("=" * 60)
# Manual calculation — understanding the math behind each metric:
# MSE: average of squared errors (penalises large errors heavily)
# RMSE: square root of MSE (same unit as the target, easier to interpret)
# MAE: average of absolute errors (more robust to outliers than MSE)
# R²: fraction of variance explained (1.0 = perfect, 0.0 = no better than guessing the mean)
mse_manual  = np.mean((y_test.values - y_pred_test) ** 2)
rmse_manual = np.sqrt(mse_manual)
mae_manual  = np.mean(np.abs(y_test.values - y_pred_test))
r2_manual   = 1 - np.sum((y_test.values - y_pred_test)**2) / \
                  np.sum((y_test.values - y_test.mean())**2)
# Verify our manual formulas match sklearn's built-in implementations
mse_sk  = mean_squared_error(y_test, y_pred_test)
mae_sk  = mean_absolute_error(y_test, y_pred_test)
r2_sk   = r2_score(y_test, y_pred_test)
print(f"MSE:   {mse_manual:.1f} ms²")
print(f"RMSE:  {rmse_manual:.1f} ms")
print(f"MAE:   {mae_manual:.1f} ms")
print(f"R²:    {r2_manual:.3f}")
print(f"sklearn values match manual values: "
      f"{np.isclose(mse_manual, mse_sk) and np.isclose(r2_manual, r2_sk)}")

print("\n" + "=" * 60)
print("TASK 2 — Residual analysis")
print("=" * 60)
# Build a table of predictions and residuals, then find the 5 largest positive residuals
# In security terms, these are the measurements where the actual response was furthest above expected
test_df = X_test.copy()
test_df['actual']    = y_test.values
test_df['predicted'] = y_pred_test
test_df['residual']  = y_test.values - y_pred_test
print(f"Mean residual: {test_df['residual'].mean():.1f} ms")
print(f"Std residual:  {test_df['residual'].std():.1f} ms")
print("Top 5 largest positive residuals:")
top5 = test_df.nlargest(5, 'residual')
print(top5.to_string(index=False))

print("\n" + "=" * 60)
print("TASK 3 — Security baseline anomaly detection")
print("=" * 60)
# Learn what "normal" looks like from training residuals, then flag outliers
# The 3-sigma rule: points beyond 3 standard deviations are statistically rare
# (~0.3% counting both sides, about half of that above the line)
train_residuals = y_train.values - y_pred_train
sigma = np.std(train_residuals)
alert_threshold = 3 * sigma
test_residuals  = y_test.values - y_pred_test
flagged = np.sum(test_residuals > alert_threshold)
# Simulate 50 measurements during an attack: the same line plus 20 to 120 ms of extra delay
attack_rps = np.random.uniform(5, 200, 50)
attack_ms  = 1.8 * attack_rps + 30 + np.random.normal(0, 15, 50) + np.random.uniform(20, 120, 50)
attack_residuals = attack_ms - model.predict(pd.DataFrame({"requests_per_second": attack_rps}))
caught = np.sum(attack_residuals > alert_threshold)
print(f"Training σ:             {sigma:.1f} ms")
print(f"Alert threshold (3σ):   {alert_threshold:.1f} ms")
print(f"Normal traffic flagged: {flagged} / {len(y_test)}")
print(f"Attack traffic caught:  {caught} / {len(attack_residuals)}")

print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Threshold sensitivity analysis")
print("=" * 60)
# Sweep k from 1.5 to 4.0 to see the trade-off: lower k = more alerts (noisier),
# higher k = fewer alerts (may miss real anomalies). Same idea as tuning IDS sensitivity.
print(f"{'k':>5} {'threshold':>14} {'flagged':>10} {'flag_rate':>10} {'caught':>8}")
print("-" * 51)
for k in np.arange(1.5, 4.1, 0.5):
    thresh  = k * sigma
    flagged = np.sum(test_residuals > thresh)
    rate    = flagged / len(test_residuals)
    caught  = np.sum(attack_residuals > thresh)
    print(f"{k:>5.1f} {thresh:>12.1f} ms {flagged:>8} {rate:>9.1%} {caught:>8}")
