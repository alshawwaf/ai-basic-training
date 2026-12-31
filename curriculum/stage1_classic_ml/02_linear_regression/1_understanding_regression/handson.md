# Lab: Understanding Regression

You create the measurements of the web server and inspect them before any model comes near. Add each block to the same file and run the file after each step.

## Step 1: Create the data

Create a file `01_understanding_regression.py` and start with this:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

np.random.seed(42)
n = 500
requests_per_second = np.random.uniform(5, 200, n)
response_time_ms = 1.8 * requests_per_second + 30 + np.random.normal(0, 15, n)
df = pd.DataFrame({
    "requests_per_second": requests_per_second,
    "response_time_ms": response_time_ms
})
```

`np.random.seed(42)` makes the random numbers repeatable. Without it, every run gives different data, and your results will not match this guide.

## Step 2: Check shape, types and gaps

```python
print("=" * 60)
print("TASK 1 — Dataset Inspection")
print("=" * 60)

print(f"Dataset shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"Dtypes:\n{df.dtypes}")
print(f"\nFirst 5 rows:\n{df.head()}")
print(f"\nMissing values:\n{df.isnull().sum()}")
```

You should see the shape `(500, 2)`, both columns as `float64`, and zero missing values. The first row is 78.0 requests per second with 175.6 ms.

## Step 3: Read the summary

`describe()` sums up each column in eight figures. Use it to look for values that cannot be true:

```python
print("\n" + "=" * 60)
print("TASK 2 — Summary Statistics")
print("=" * 60)

print(df.describe())
```

The output is:

```text
       requests_per_second  response_time_ms
count           500.000000        500.000000
mean            102.219534        214.109459
std              58.244240        106.937417
min               5.987009         19.038303
25%              52.049540        123.010677
50%             105.066931        217.713600
75%             152.444352        307.258582
max             198.628135        412.860581
```

Ask whether the numbers make sense. No response time is negative, and the load stays between 5 and 200 as planned. The mean and the middle value (50%) lie close together, so no extreme rows pull the average away.

## Step 4: Draw the scatter plot

```python
print("\n" + "=" * 60)
print("TASK 3 — Scatter Plot")
print("=" * 60)

plt.figure(figsize=(8, 5))
plt.scatter(df["requests_per_second"], df["response_time_ms"], alpha=0.4)
plt.xlabel("Requests per Second")
plt.ylabel("Response Time (ms)")
plt.title("Server Load vs Response Time")
plt.tight_layout()
plt.show()

print("\nDone: you inspected the data and drew load against response time.")
```

The points rise evenly from left to right, so a straight line is a reasonable model. The input belongs on the x-axis and the target on the y-axis. If you swap them, the slope no longer reads as "milliseconds per request".

## Step 5: Number or label?

For each question, decide between regression and classification before you read on:

1. How many login attempts will the VPN gateway receive in the next hour?
2. Is this email phishing or legitimate?
3. How many minutes will this DDoS attack last?

> **Note:** Questions 1 and 3 are regression. The answer is a number, and it matters how far off you are. Question 2 is classification, because the answer is one of two labels.
