# Lab: Fit and Predict

You train the line, read its two numbers and use it to predict response times. Add each block to the same file and run the file after each step.

## Step 1: Set up the data and the split

Create a file `03_fit_and_predict.py`:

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

## Step 2: Fit the line

One call to `fit()` does all the learning. Afterwards you read the two numbers from the model:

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

You should see 1.82 and 28.07. The data was made with 1.8 and 30, so the model came close from 400 noisy rows. If you call `predict()` before `fit()`, you get a `NotFittedError`.

## Step 3: Predict the test rows

Now the model meets 100 rows it has never seen. Put its answers next to the real ones. The third column is the residual, the actual value minus the prediction:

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

```text
 actual  predicted  residual
  253.5      265.2     -11.7
  307.3      326.2     -19.0
   55.4       62.4      -7.0
  107.0      123.0     -15.9
  357.4      358.9      -1.4
```

All five residuals are negative by chance. Over the whole test set their average is 1.1 ms.

## Step 4: Predict for loads you choose

What does the model expect at 50, 100 and 150 requests per second? `predict()` wants a table, so each load gets its own pair of brackets. A plain list such as `[50, 100, 150]` ends in the error `Expected 2D array`.

```python
print("\n" + "=" * 60)
print("TASK 3 — Predictions at specific load values")
print("=" * 60)

load_values = np.array([[50], [100], [150]])
predictions = model.predict(load_values)
for rps, ms in zip([50, 100, 150], predictions):
    print(f"At {rps:3d} rps: predicted response time = {ms:.1f} ms")
```

The answers are 119.0, 209.9 and 300.8 ms. You also see a `UserWarning` about feature names: the model was fitted on a named column and now gets a plain array. The predictions are correct.

## Step 5: Draw the line

To draw the model, ask it for 200 predictions from the smallest to the largest load, and connect them. The test points go into the same picture:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Regression line visualisation")
print("=" * 60)

x_min, x_max = X.min().values[0], X.max().values[0]
x_line = np.linspace(x_min, x_max, 200).reshape(-1, 1)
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

print("\nDone: you fitted a line and used it to predict response times.")
```

The line runs through the middle of the test points, although it never saw them. Points above the line answered more slowly than expected. Remember them for the next step.
