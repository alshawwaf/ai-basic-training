# Understanding Regression

> Back to [Lesson 1.2: Linear Regression](../README.md)

---

## What You Will Learn

- The difference between regression and classification problems
- When to choose regression over classification
- How to inspect a dataset before modelling
- How to create a scatter plot and visually judge whether a linear relationship exists

---

## Concept: Regression vs Classification

> **Want to go deeper?** [Linear regression — Wikipedia](https://en.wikipedia.org/wiki/Linear_regression)

Machine learning problems divide into two broad types depending on what you are trying to predict.

| Property | Regression | Classification |
|:--|:--|:--|
| **Output** | A continuous number | A category / label |
| **Example output** | 145 ms response time | "attack" or "benign" |
| **Error metric** | MSE, RMSE, MAE, R² | Accuracy, F1, AUC |
| **Sklearn class** | `LinearRegression` | `LogisticRegression`, `DecisionTreeClassifier` |

**Security examples:**

| Task | Type | Why |
|:--|:--|:--|
| **Predict server response time** | Regression | Output is a millisecond value |
| **Classify a URL as phishing or not** | Classification | Output is one of two labels |
| **Estimate bytes exfiltrated** | Regression | Output is a byte count |
| **Flag a login as fraudulent** | Classification | Output is a yes/no decision |

The rule of thumb: if you can put your output on a number line and care about *how far off* you are, use regression. If you only care about *which bucket* the output falls into, use classification.

<div class="lecture-visual">
  <img src="/static/lecture_assets/regression_vs_classification.png" alt="Left panel showing a number-line from 0 to 300 ms with predicted 145.2 and actual 148.0 marked, error of 2.8 ms; right panel showing two big bucket boxes labelled BENIGN and ATTACK with a prediction arrow landing in ATTACK">
  <div class="vis-caption">Regression error has a magnitude in the same units as the target. Classification error is just "wrong bucket" — no distance, no in-between.</div>
</div>

---

## Concept: The Server Response Time Dataset

This workshop uses a synthetic dataset representing a web server under varying load:

| Column                | Type  | Meaning                                                          |
|:----------------------|:------|:-----------------------------------------------------------------|
| `requests_per_second` | Float | Number of HTTP requests arriving each second (the input feature) |
| `response_time_ms`    | Float | Average response time in milliseconds (what we predict)          |

The relationship is approximately linear: as load increases, response time rises proportionally — until the server saturates. In this dataset we keep load in the linear range (5–200 rps) so that linear regression is appropriate.

**Why this matters for security:** A trained baseline says "at X rps, the server should respond in Y ms ± Z ms". Any observation that deviates far beyond that band is suspicious — it could indicate a DoS flood, resource exhaustion, or a background process consuming CPU.

---

## Concept: Exploratory Data Analysis (EDA)

Before fitting any model you should understand your data:

1. **Shape** — how many rows and columns?
2. **Types** — are columns numeric or categorical?
3. **Summary statistics** — mean, min, max, standard deviation
4. **Missing values** — any NaN entries?
5. **Distribution** — does a scatter plot suggest linearity?

These steps catch problems early (e.g., outliers, wrong data types, missing values) and tell you whether your modelling assumption (linear relationship) is reasonable.

---

## Concept: Reading a Scatter Plot

A scatter plot of `requests_per_second` (x-axis) vs `response_time_ms` (y-axis) shows:

- **Positive linear trend** — points slope upward left to right → linear regression is appropriate
- **Curve** — suggests a polynomial or non-linear model
- **No pattern** — suggests the features are not predictive
- **Outliers** — individual points far from the main cloud; investigate before trusting them

For our server data you should see a clear positive trend with some Gaussian noise around a straight line — points start near `(5 rps, ~40 ms)` and rise steadily toward `(200 rps, ~390 ms)`, scattered loosely around an imaginary diagonal. The cloud is tight enough that you can mentally draw the best-fit line with a ruler, which is exactly what `LinearRegression` will do for you in the next exercise.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_scatter_raw.png" alt="Scatter plot of 500 cyan points showing requests_per_second on the x-axis and response_time_ms on the y-axis with a clear upward linear trend">
  <div class="vis-caption">Real output of <code>plt.scatter(df['requests_per_second'], df['response_time_ms'])</code> on the lab dataset. The points follow a straight line, so linear regression is the right tool.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Load and Inspect the Dataset

Generate the synthetic server dataset using the provided seed so your results match the expected output. Print the shape, data types, and first five rows. Count any missing values.

### Task 2: Summary Statistics

Call `.describe()` on the DataFrame and print it. Then answer in a comment: what is the approximate average response time? What is the maximum requests per second in the dataset?

### Task 3: Scatter Plot

Create a matplotlib scatter plot of `requests_per_second` vs `response_time_ms`. Add axis labels and a title. Save or show the figure. Visually judge whether a straight line would fit well — write your answer as a comment.

### Task 4 (BONUS) — Regression or Classification?

For each of these three security scenarios, write a comment stating whether you would use regression or classification and why.

1. How many login attempts will the VPN gateway receive in the next hour?
2. Is this email phishing or legitimate?
3. How many minutes will this DDoS attack last?

> **Answer:** 1 and 3 are **regression**: the answer is a number, and it matters how far off you are. 2 is **classification**: the answer is one of two labels.

---

## Expected Outputs

```text
Dataset shape: (500, 2)
Columns: ['requests_per_second', 'response_time_ms']
Dtypes:
requests_per_second    float64
response_time_ms       float64
dtype: object

First 5 rows:
   requests_per_second  response_time_ms
0            78.035323        175.589921
1           190.389290        400.843284
2           147.738819        310.186231
3           121.738404        240.475573
4            35.423635         80.286323

Missing values:
requests_per_second    0
response_time_ms       0
dtype: int64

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

The scatter plot opens in a window and shows a clear upward trend.

---

## Common Mistakes

| Mistake                                              | Consequence                                     | Fix                                                    |
|:-----------------------------------------------------|:------------------------------------------------|:-------------------------------------------------------|
| Forgetting to set `np.random.seed()`                 | Different numbers each run; results don't match | Always set seed before generating data                 |
| Calling `.info()` instead of `.describe()` for stats | No numeric summaries                            | Use `.describe()` for statistics, `.info()` for dtypes |
| Plotting y on x-axis and x on y-axis                 | Misleading chart                                | Feature (input) → x-axis; target (output) → y-axis     |
| Skipping EDA and jumping straight to modelling       | Undetected issues corrupt the model             | Always inspect data first                              |

---

## Where next

- **Do the lab:** [Lab 1: Understanding Regression](handson.md)
- **Solution script:** [solution_understanding_regression.py](solution_understanding_regression.py)
- **Next exercise:** [Train/Test Split](../2_train_test_split/lecture.md)
- **Lesson index:** [Lesson 1.2: Linear Regression](../README.md)
