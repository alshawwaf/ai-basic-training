# What the Model Actually Sees

> Read this guide fully before opening the lab.

---

## What You Will Learn

- How to print a 2D array as a formatted number grid
- Why the model receives numbers — never images, never log lines, never text
- How to measure which features carry the most predictive information
- How this structure maps directly onto real security data

---

## Concept: The Model's View of the World

> **Want to go deeper?** [Supervised Learning — Wikipedia](https://en.wikipedia.org/wiki/Supervised_learning)

This is the most important conceptual shift in all of machine learning. The same digit looks completely different to a human, as an array, and to the model:

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_pipeline.png" alt="Three panels: a greyscale digit 0 at the top left, the same digit as an 8x8 grid of numbers at the top right, and one flat row of 64 numbers below">
  <div class="vis-caption">Real <code>digits.images[0]</code> in three forms. Only the bottom one, the flat row of 64 numbers, is what the model receives.</div>
</div>

64 numbers. That is the complete input. No concept of "up", "down", "left", "right." No idea that these are pixels. No visual intuition of any kind.

The model learns to map these 64 numbers to the correct digit label purely through exposure to many labelled examples. This is both the power and the limitation of classical ML.

---

## Concept: The Security Equivalent

In a network intrusion detection dataset, one connection is also a flat row of numbers. The shape is the same as for a digit. Only the meaning of each column is different:

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_security_parallel.png" alt="Two strips of numbers: the digits row 0 0 5 13 9 1 0 0 0 0 with label 0, and the security row 1048576 443 2.4 1024 0 3 1 0.87 1024 with label malicious">
  <div class="vis-caption">Two different domains, one input shape: a flat row of numbers plus a label.</div>
</div>

The model never "sees" a packet — it sees numbers.

The table below maps the digits domain to the security domain:

| Concept       | Digits                | Network intrusion                         |
|:--------------|:----------------------|:------------------------------------------|
| Features      | 64 pixel values       | bytes, ports, flags, duration, entropy... |
| Feature type  | Pixel brightness 0–16 | Mixed: counts, rates, booleans, ratios    |
| Label         | Digit 0–9             | benign / malicious                        |
| Samples       | 1,797 images          | Millions of connections per day           |
| Feature scale | All 0–16              | Wildly different scales — bytes vs ratios |
| Class balance | ~180 per class        | Often 99:1 or worse                       |

The algorithm — logistic regression, decision tree, random forest — operates identically regardless of domain. You load the numbers, split them, fit the model, evaluate. The domain expertise comes in when you decide which numbers to include and how to engineer them.

**The universal ML pipeline — same for any domain:**

| Step | Stage                                      | Role             |
|-----:|:-------------------------------------------|:-----------------|
|    1 | **Raw data** (images, logs, URLs)          | Domain knowledge |
|    2 | **Numeric features** (flat row of numbers) | Domain-agnostic  |
|    3 | **Model** `.fit()`                         | Domain-agnostic  |
|    4 | **Prediction** `.predict()` → digit: 0     | Domain knowledge |

---

## Concept: Feature Correlation with the Target

A feature that is highly correlated with the label is likely to be useful. The reverse is not true, as you will see below.

```python
df.corr()["target"]
```

This computes the Pearson correlation between every column and the `target` column. Values range from -1 (perfect inverse relationship) to +1 (perfect positive relationship). We take the absolute value because either direction is useful.

```text
Top 10 pixels most correlated with digit label:
pixel_52    0.39
pixel_27    0.28
pixel_35    0.27
pixel_12    0.24
pixel_28    0.23
pixel_33    0.22
pixel_29    0.22
pixel_14    0.21
pixel_6     0.20
pixel_60    0.20
Name: target, dtype: float64
```

These are the ten highest values. The best pixel, `pixel_52`, reaches 0.39, which is a moderate link at most. `pixel_0`, `pixel_32` and `pixel_39` get `NaN` instead of a number, because a pixel that never changes has no correlation with anything.

Laid back onto the 8×8 grid, the 64 values look like this:

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_correlation.png" alt="Left: an 8x8 heatmap of the absolute correlation of each pixel with the label, brightest at row 6, column 4 with 0.39. Right: a real digit 3 with pixels 52, 27 and 35 boxed in cyan">
  <div class="vis-caption">Real <code>df.corrwith(df['target']).abs()</code>. Bright cells rise or fall with the label. The left edge is dark, because it is almost never inked.</div>
</div>

**Caveat:** Correlation only measures straight-line relationships, and here it treats the labels 0 to 9 as if they were amounts. `pixel_43` shows the problem. Its correlation is 0.01, yet its average brightness is 12.4 for the digit 4 and 0.6 for the digit 9. The pixel separates those two digits well, but its value goes up and down across 0 to 9, so the straight-line measure misses it. This is a useful fast filter, not a definitive answer. Feature importance from the trained model (Lesson 1.4) is a more reliable measure.

---

## Concept: Identifying Pixel Position from Index

In an 8×8 grid, pixel index `i` corresponds to:

```text
row = i // 8   (integer division)
col = i % 8    (remainder)
```

So `pixel_52`:

```text
row = 52 // 8 = 6
col = 52 % 8 = 4
```

That is row 6, column 4, counting from 0. Here is the full mapping:

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_index_grid.png" alt="An 8x8 grid where every cell shows its flat index from 0 to 63, with cell number 52 boxed in red">
  <div class="vis-caption">Every flat index laid back onto the 8×8 grid. <code>pixel_52</code> is in row 6, column 4.</div>
</div>

`pixel_52` sits just right of centre, near the bottom. This makes sense: pixels in the middle columns carry ink from the actual strokes, while the pixels on the left and right edges are almost always blank background.

---

## Concept: f-String Number Formatting

To print a number in exactly 2 characters (so columns align):

```python
f"{v:2d}"  # integer, minimum 2 characters wide
```

Examples:

```text
f"{0:2d}" -> " 0" (padded with a space)
f"{9:2d}" -> " 9"
f"{13:2d}" -> "13" (no padding needed)
f"{5:2d}" -> " 5"
```

Printing the whole row:

```python
"  ".join(f"{v:2d}" for v in row)
```

`"  ".join(...)` puts two spaces between each number. The result is a clean aligned grid.

---

## What Each Task Asks You to Do

### Task 1: Print one image as a number grid

Take `digits.images[0]` — the first image as an 8×8 array.

Call `.astype(int)` on it first (converts float64 → int for cleaner printing).

Loop over each of the 8 rows. For each row, use `"  ".join(f"{v:2d}" for v in row)` to produce one formatted line.

### Task 2: Compare digit 1 and digit 7 as number grids

Print one example of each, side by side. After printing, ask yourself:

- Which rows look the same?
- Which rows look different?
- Could you write an if/else rule to separate them?

The exercise of trying to write rules manually builds intuition for what the model has to figure out automatically.

### Task 3: Feature correlations

```python
correlations = df.corr()["target"].abs().sort_values(ascending=False)
```

The first entry will always be `target` itself (correlation = 1.0). Slice it off with `.iloc[1:11]` or use `.drop("target")` before sorting. The three pixels that never change give `NaN` and are sorted to the end.

### Task 4: Visualise correlations as a heatmap (Bonus)

The correlation values per pixel can be reshaped from a 64-element array back into an 8×8 grid and plotted. This shows where the pixels with a straight-line link to the label sit. The three blank cells are the pixels that never change. They also cause a `RuntimeWarning` about a division, which you can ignore.

```python
corr_values = df.drop(columns=["target"]).corrwith(df["target"]).abs().values
corr_grid = corr_values.reshape(8, 8)
plt.imshow(corr_grid, cmap="hot")
```

---

## Connecting It All

After completing all 5 exercises, you have done the full EDA cycle:

1. **Loaded** the data and understood its structure
2. **Checked statistics** — shape, ranges, missing values, useless features
3. **Checked class balance** — confirmed it is safe to use accuracy here
4. **Visualised** — confirmed data looks as expected, predicted hard class pairs
5. **Understood the model's input** — a flat row of numbers, no magic

This is not a one-time exercise. This is how every ML project begins — every single time. The specific dataset and domain change; the questions you ask do not.

---

## Where next

- **Do the lab:** [Lab 5: What the Model Actually Sees](handson.md)
- **Solution script:** [solution_what_model_sees.py](solution_what_model_sees.py)
- **Next lesson:** [Lesson 1.2: Linear Regression](../../../02_linear_regression/README.md)
- **Lesson index:** [Lesson 1.1: What is Machine Learning?](../../README.md)
