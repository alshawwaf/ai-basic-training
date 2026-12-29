# Lab — Exercise 3: Fit and Predict

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_fit_and_predict.py` in this folder.

---

## Step 2: Add the imports and setup

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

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
```

---

## Step 3: Fit the model and inspect its parameters

After `.fit()`, `model.coef_[0]` is the slope and `model.intercept_` is the y-intercept. Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Fit the model, inspect slope and intercept")
print("=" * 60)

model = LinearRegression()
model.fit(X_train, y_train)
slope     = model.coef_[0]
intercept = model.intercept_
print(f"Slope (coef):  {slope:.2f} ms per request/second")
print(f"Intercept:     {intercept:.2f} ms (baseline overhead)")
```

Run your file. You should see:

```text
Slope (coef):  1.82 ms per request/second
Intercept:     28.07 ms (baseline overhead)
```

The data was generated with a slope of 1.8 and an intercept of 30. The model found both closely from 400 noisy rows.

---

## Step 4: Predict on the test set

`model.predict(X_test)` applies the learned equation to every row in the test set. Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 2 — Predictions vs actuals (first 5 rows)")
print("=" * 60)

y_pred = model.predict(X_test)
results = pd.DataFrame({
    'actual':    y_test.values,
    'predicted': y_pred,
    'residual':  y_test.values - y_pred
})
print(results.head().round(1).to_string(index=False))
```

Run your file. You should see:

```text
 actual  predicted  residual
  253.5      265.2     -11.7
  307.3      326.2     -19.0
   55.4       62.4      -7.0
  107.0      123.0     -15.9
  357.4      358.9      -1.4
```

The residuals (actual minus predicted) are small: these five are all within ±20 ms. That all five are negative is chance. Over the whole test set the average residual is 1.1 ms.

---

## Step 5: Predict at specific load values

`model.predict()` requires a 2D input — use `np.array([[value]])` for a single prediction. Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 3 — Predictions at specific load values")
print("=" * 60)

load_values = np.array([[50], [100], [150]])
predictions = model.predict(load_values)
for rps, ms in zip([50, 100, 150], predictions):
    print(f"At {rps:3d} rps: predicted response time = {ms:.1f} ms")
```

```text
At  50 rps: predicted response time = 119.0 ms
At 100 rps: predicted response time = 209.9 ms
At 150 rps: predicted response time = 300.8 ms
```

You will also see a `UserWarning` that X does not have valid feature names. It appears because the model was fitted on a DataFrame with a named column and now receives a plain array. The predictions are correct, so you can ignore it here.

---

## Step 6: Visualise the regression line

Plot the test set as scatter and overlay the fitted line in red. Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Regression line visualisation")
print("=" * 60)

x_line = np.linspace(X.min().values[0], X.max().values[0], 200).reshape(-1, 1)
y_line = model.predict(x_line)

plt.figure(figsize=(8, 5))
plt.scatter(X_test, y_test, alpha=0.4, label="Actual (test set)")
plt.plot(x_line, y_line, color="red", linewidth=2, label="Model prediction")
plt.xlabel("Requests per Second")
plt.ylabel("Response Time (ms)")
plt.title("Server Load vs Response Time — Regression Line")
plt.legend()
plt.tight_layout()
plt.show()
```

---

## Step 7: Add the completion message

```python
print("\n--- Exercise 3 complete. Move to 04_evaluate_regression.py ---")
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching [solution_fit_and_predict.py](solution_fit_and_predict.py) file if anything looks different. It uses the same data and prints the same numbers.

---

## Where next

- **Read the lecture:** [Exercise 3: Fit and Predict](lecture.md)
- **Solution script:** [solution_fit_and_predict.py](solution_fit_and_predict.py)
- **Next exercise:** [Evaluate Regression and Build a Security Baseline](../4_evaluate_regression/lecture.md)
- **Lesson index:** [Lesson 1.2: Linear Regression](../README.md)
