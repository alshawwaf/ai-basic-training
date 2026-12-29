# Shape, Statistics, and Missing Values

> Read this guide fully before opening the lab.

---

## What You Will Learn

- Why checking statistics is the very first step of every ML project
- How `.describe()` summarises an entire dataset in one call
- What zero-variance features are and why they are useless
- How to find and handle missing values — a near-universal problem in security data

---

## Concept: Why Statistics Before Modelling

> **Want to go deeper?** [Supervised Learning — Wikipedia](https://en.wikipedia.org/wiki/Supervised_learning)

It is tempting to skip straight to training a model. Don't.

Problems hidden in data that are not caught here will cause the model to fail later — silently, in ways that are hard to trace back to the root cause. Every experienced ML practitioner checks these things first, every time.

**What you are protecting against:**

| Problem                             | Symptom if missed                                              | How statistics catches it                                         |
|:------------------------------------|:---------------------------------------------------------------|:------------------------------------------------------------------|
| Wrong data loaded                   | Model behaves strangely                                        | `.shape` doesn't match expectation                                |
| Features on wildly different scales | Algorithms that use distance (KNN, SVM, k-means) behave poorly | `.describe()` shows one feature ranging 0–16, another 0–1,000,000 |
| Zero-variance features              | Model wastes capacity on useless inputs                        | `std = 0` in `.describe()`                                        |
| Missing values                      | Silent NaN propagation, wrong predictions                      | `.isnull().sum()` > 0                                             |
| Outliers / data entry errors        | Model skewed by impossible values                              | `.describe()` max/min looks wrong                                 |

In security data **all five of these are common.** Logs come from multiple sensors with inconsistent formats, sensor outages leave gaps, and network metrics like `bytes_sent` span many orders of magnitude.

---

## Concept: `.describe()` — One Call, Everything

`df.describe()` returns a table of summary statistics for every numeric column. Here is the real output for five columns of the digits DataFrame:

<div class="lecture-visual">
  <img src="/static/lecture_assets/statistics_describe.png" alt="A pandas describe table for the columns pixel_0, pixel_10, pixel_36, pixel_63 and target with the rows count, mean, std, min, 25%, 50%, 75% and max; the std row is highlighted in yellow and the pixel_0 column is in red because it is always 0">
  <div class="vis-caption">Real <code>df[[...]].describe().round(2)</code> output. The yellow row, <code>std</code>, is the one to read first. The red column never changes.</div>
</div>

The rows are the number of non-null values, the average, the standard deviation (spread), the smallest value, the 25th percentile, the median, the 75th percentile and the largest value.

**Reading this table:**

- `pixel_0` has `mean=0` and `std=0` — it **never changes**. It is always white background. Feeding it to the model is harmless but wasteful — it carries zero predictive information.
- `pixel_36` (in the centre of the 8×8 grid) has `std=5.93`, so it varies a lot. That variation is something the model can learn from.
- `pixel_63` (the bottom right corner) has `std=1.86` and a 75th percentile of 0: it is blank in most images.
- `target` ranges from 0 to 9 as expected — confirms labels loaded correctly.

---

## Concept: Standard Deviation and Feature Usefulness

Standard deviation measures **how much a feature varies across samples**.

```text
High std → the feature takes many different values → potentially informative
Low std → the feature is nearly constant → little or no information
Zero std → the feature never changes → completely useless
```

**Feature usefulness spectrum**

| Standard deviation | Verdict         | Example          | Why                        |
|:-------------------|:----------------|:-----------------|:---------------------------|
| `std = 0`          | **USELESS**     | `pixel_0`        | always 0 — never changes   |
| `std = 1.86`       | **LITTLE**      | `pixel_63`       | blank in 94% of the images |
| `std = 5.93`       | **MORE ROOM FOR SIGNAL** | `pixel_36` | varies 0–16 across samples |
| `std = 6.54`       | **HIGHEST HERE** | `pixel_42`      | the most variable pixel in this dataset |

For values between 0 and 16 the standard deviation cannot go above about 8, so 6.54 is already high. A high value means the feature *can* carry signal. It does not prove that the variation lines up with the label.

A feature that is always the same value for every sample tells the model nothing at all. When you are working with real data, removing zero-variance features before training is standard practice.

In this dataset three pixels are always 0: `pixel_0` (the top left corner), `pixel_32` (left edge) and `pixel_39` (right edge). You can drop them safely. The other pixels in the first column are almost always 0 too: `pixel_8`, for example, has ink in fewer than 1 image in 200.

Plotting the standard deviation of all 64 pixels makes the quiet ones easy to spot:

<div class="lecture-visual">
  <img src="/static/lecture_assets/statistics_pixel_std.png" alt="Bar chart of the standard deviation of all 64 pixels, with red bars at the 12 pixels below 0.5, orange bars up to 3 and tall cyan bars for the other 44 pixels">
  <div class="vis-caption">Real <code>df.std()</code> for all 64 pixels. Red = std below 0.5 (12 pixels), orange = 0.5 to 3 (8 pixels), cyan = above 3 (44 pixels).</div>
</div>

Mapped back onto the 8×8 grid, the red pixels sit on the left and right edges, where digits are almost never drawn:

<div class="lecture-visual">
  <img src="/static/lecture_assets/statistics_useless_pixels.png" alt="Two images side by side: the average of all 1797 digits as a soft greyscale blob, and the same image with red squares on the whole left column and on four pixels of the right edge">
  <div class="vis-caption">The 12 pixels with a standard deviation below 0.5: the whole left column and four pixels on the right edge. A model gains almost nothing from them.</div>
</div>

---

## Concept: Missing Values

pandas represents missing data as `NaN` (Not a Number). Most ML algorithms cannot handle NaN directly — they will either crash or produce wrong predictions silently.

The two-step check:

```python
df.isnull().sum()  # count of NaN per column
df.isnull().sum().sum()  # total NaN across the whole DataFrame
```

If you find missing values, your options are:

| Strategy                           | When to use it                                                                                |
|:-----------------------------------|:----------------------------------------------------------------------------------------------|
| **Drop rows** with NaN             | When few rows are affected and data is plentiful                                              |
| **Fill with median**               | For numeric features — robust to outliers                                                     |
| **Fill with mode**                 | For categorical features                                                                      |
| **Fill with a separate indicator** | When "missing" is itself meaningful (e.g., a field that only appears in certain attack types) |
| **Impute with a model**            | Advanced — use when data is scarce and missingness pattern is random                          |

In security data, "the field is missing" is sometimes a signal — an endpoint that stops sending heartbeats may be compromised. Dropping that information can cost you detections.

---

## Concept: Value Ranges and Feature Scaling

Look at `.describe()` and ask: do the features all live on similar scales?

This matters because many algorithms treat features as if they represent distances in space:

```text
Feature A: bytes_sent      range 0 – 2,000,000,000
Feature B: unique_ports    range 0 – 65,535
Feature C: syn_flag_ratio  range 0.0 – 1.0
```

An algorithm using Euclidean distance will be dominated entirely by `bytes_sent` — one feature will overwhelm all others simply because its numbers are bigger. This is not what you want.

Two data points, described by these three features:

<div class="lecture-visual">
  <img src="/static/lecture_assets/statistics_scale_problem.png" alt="Three side by side bar charts for bytes_sent unique_ports and syn_flag_ratio showing two points each; bytes_sent values are around one billion, unique_ports are 443 and 80, syn_flag_ratio is 0.8 and 0.1">
  <div class="vis-caption">The same two data points, three features, three scales. The bars of <code>bytes_sent</code> look the same, because 500 extra bytes are nothing next to a billion.</div>
</div>

**Euclidean distance ≈ 618.** The 500 extra bytes count the most, although they mean nothing in a transfer of a billion bytes. The 363 ports come second. `syn_flag_ratio` differs by 0.7, which is 70% of its whole range, and changes the result by less than 0.001. It is invisible to the math, even though it may be the most important signal.

The fix is **normalisation** (also called scaling). You will use it in Lesson 1.3 and study it in Lesson 2.1. For now, notice the problem exists.

In the digits dataset all features share the same 0–16 scale, so this is not an issue here. It very often is in real security logs.

---

## What Each Task Asks You to Do

### Task 1: Print shape and class information

Print the number of samples, number of features (excluding target), and the list of class labels.

Use:

- `digits.data.shape[0]` — rows
- `digits.data.shape[1]` — columns
- `digits.target_names` — label list

### Task 2: Print value range

Use `digits.data.min()` and `digits.data.max()` — these operate on the entire array and return a single number each.

### Task 3: Summary statistics with `.describe()`

Select just 5 columns (`pixel_0`, `pixel_10`, `pixel_36`, `pixel_63`, `target`) to keep the output readable. Call `.describe()` then `.round(2)` on the result.

Look for:

- Which pixel has `std = 0`? It is always blank.
- Is `target` min/max within the expected 0–9 range?

### Task 4: Check for missing values

Two calls chained:

```python
df.isnull().sum()  # per column
df.isnull().sum().sum()  # total
```

**Bonus — find zero-variance features**
`df.drop(columns=["target"]).std()` gives you the standard deviation of every pixel. Sort ascending to see which vary least. The first three are `pixel_0`, `pixel_32` and `pixel_39`, all with 0.

---

## Common Mistakes

**All `std` values show as `0.00` for every column**
You selected only pixels that are always blank, such as `pixel_0`, `pixel_32` and `pixel_39`. Use the five columns from Task 3.

**`digits.data.min()` and `df.min()` do not give the same result**
`digits.data.min()` returns a single scalar (min across all values). `df.min()` returns a Series (min per column). Both are useful; make sure you are using the right one for each task.

---

## Where next

- **Do the lab:** [Lab 2: Shape, Statistics, and Missing Values](handson.md)
- **Solution script:** [solution_statistics.py](solution_statistics.py)
- **Next exercise:** [Class Balance & the Accuracy Trap](../3_class_balance/lecture.md)
- **Lesson index:** [Lesson 1.1: What is Machine Learning?](../../README.md)
