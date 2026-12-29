# Linear Regression

Linear regression predicts a number by fitting a straight line. Here it learns how a web server's response time grows with traffic, and that line becomes a baseline: a response far above it is a sign of a denial-of-service attack or a server in trouble.

---

## Concept: Predicting a Number

Linear regression answers the question: **"Given input X, what number do I expect for output Y?"**

It fits a straight line through your data:

Imagine a scatter plot: **Requests/sec** on the x-axis, **Response Time (ms)** on the y-axis. Data points form an upward-sloping cloud, and the line of best fit cuts through the middle.

```text
y = (weight × x) + bias
```

| Term                     | Meaning                      |
|:-------------------------|:-----------------------------|
| **weight** (coefficient) | How many ms per extra req/s  |
| **bias** (intercept)     | Baseline ms when traffic = 0 |

The model learns the best `weight` and `bias` to minimise the gap between its predictions and the actual values.

---

## Real-Life Example: Server Response Time

You're monitoring a web server. As traffic increases, response time goes up.
Can you predict response time from requests-per-second?

**Why this matters for security:**

- Build a "normal behaviour" baseline
- If predicted response time = 120ms but actual = 4000ms → possible DoS attack or resource exhaustion
- This is the foundation of anomaly detection

---

## The Maths (plain English)

```text
response_time = coefficient × requests_per_second + intercept
```

- **Coefficient** — how many extra milliseconds per additional request/second
- **Intercept** — baseline response time when traffic = 0
- **R² score** — how well the line fits (0 = useless, 1.0 = perfect)
- **RMSE** — typical prediction error in the same units as your target (ms)

---

## Key sklearn API

In the exercises you work with 500 measurements: requests-per-second at a given moment, paired with the response time the server returned. Each row is one measurement; `X` is the traffic column, `y` is the response time column. Here's how you train and apply the model:

```python
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LinearRegression()
model.fit(X_train, y_train)  # learn the line from 400 measurements
y_pred = model.predict(X_test)  # predict response time for the remaining 100
```

---

## What to Notice When You Run It

1. The coefficient — about 1.82 ms per req/s, close to the 1.8 used to generate the data
2. R² score — about 0.98 on the test set, because the synthetic data really is a line plus noise
3. The scatter plot — your line should cut through the middle of the cloud
4. The alert table at the end of exercise 4: how many normal measurements are flagged, and how many simulated attacks are caught

---

## Limitations

Linear regression only captures **linear** relationships. Real servers often have non-linear behaviour (fine at low load, then suddenly slow). We'll handle that with neural networks in Stage 3.

---

## Try It Yourself

After running the script, try changing:

```python
requests_per_second = np.random.uniform(5, 200, n)
```

to

```python
requests_per_second = np.random.uniform(5, 2000, n)
```

Does the model still perform well? What changes in the plot?

> **Answer:** The test R² rises from 0.979 to 0.9998, but the RMSE stays at 15.3 ms. The model did not get better. The response times now cover a range about ten times wider, so the same noise is a smaller share of the total variation. This is why you report RMSE next to R².

---

## Workshop: Predicting Server Response Time and Detecting DoS Anomalies

In this workshop you will build a linear regression model that predicts a server's response time from its requests-per-second load. Along the way you will learn how to split data properly, fit a model, interpret the slope and intercept in physical terms, and evaluate your model with standard error metrics. The final exercise turns that model into a security tool: a baseline that flags anomalous response times that could indicate a Denial-of-Service attack.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **Understanding Regression** | Regression vs classification, the dataset, visualising the relationship | [Lecture](1_understanding_regression/lecture.md) | [Lab](1_understanding_regression/handson.md) | [Solution](1_understanding_regression/solution_understanding_regression.py) |
| 2 | **Train/Test Split** | Why we split data, train_test_split(), the danger of evaluating on training data | [Lecture](2_train_test_split/lecture.md) | [Lab](2_train_test_split/handson.md) | [Solution](2_train_test_split/solution_train_test_split.py) |
| 3 | **Fit and Predict** | model.fit(), model.predict(), slope and intercept, visualise the line | [Lecture](3_fit_and_predict/lecture.md) | [Lab](3_fit_and_predict/handson.md) | [Solution](3_fit_and_predict/solution_fit_and_predict.py) |
| 4 | **Evaluate Regression and Build a Security Baseline** | MSE, RMSE, MAE, R², interpret results, build a security baseline | [Lecture](4_evaluate_regression/lecture.md) | [Lab](4_evaluate_regression/handson.md) | [Solution](4_evaluate_regression/solution_evaluate_regression.py) |

### Run a solution

The scripts sit beside the lectures. Run them from the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage1_classic_ml/02_linear_regression/1_understanding_regression/solution_understanding_regression.py
```

---

## Where next

- **Next lesson:** [Lesson 1.3: Logistic Regression](../03_logistic_regression/README.md)
- **Stage index:** [Stage 1: Classic ML](../README.md)
