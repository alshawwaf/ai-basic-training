# Lab — Shape, Statistics, and Missing Values

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_statistics.py` in this folder.

---

## Step 2: Add the imports and setup

The dataset is loaded for you so you can focus on the statistics tasks. Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.datasets import load_digits

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
```

---

## Step 3: Print shape and class information

Add this to your file:

```python
print(f"Samples  : {digits.data.shape[0]}")
print(f"Features : {digits.data.shape[1]}")
print(f"Classes  : {digits.target_names}")
```

Run your file. You should see:

```text
Samples  : 1797
Features : 64
Classes  : [0 1 2 3 4 5 6 7 8 9]
```

---

## Step 4: Print value range

`digits.data.min()` and `.max()` operate on the entire array and return a single number. Add this:

```python
print(f"\nPixel value range: min={int(digits.data.min())}, max={int(digits.data.max())}")
print("(0 = white background, 16 = maximum ink density)")
```

```text
Pixel value range: min=0, max=16
(0 = white background, 16 = maximum ink density)
```

---

## Step 5: Summary statistics with `.describe()`

Select a few columns to keep the output readable. Add this:

```python
subset = df[["pixel_0", "pixel_10", "pixel_36", "pixel_63", "target"]]
print("\nSummary statistics:")
print(subset.describe().round(2))
```

Run your file. You should see:

```text
Summary statistics:
       pixel_0  pixel_10  pixel_36  pixel_63   target
count   1797.0   1797.00   1797.00   1797.00  1797.00
mean       0.0     10.38     10.30      0.36     4.49
std        0.0      5.42      5.93      1.86     2.87
min        0.0      0.00      0.00      0.00     0.00
25%        0.0      6.00      6.00      0.00     2.00
50%        0.0     12.00     13.00      0.00     4.00
75%        0.0     15.00     16.00      0.00     7.00
max        0.0     16.00     16.00     16.00     9.00
```

`pixel_0` has `std` 0: it never changes, so it carries no information. `pixel_63` is almost as quiet. Its median and 75th percentile are 0, so most images have no ink there, but a few do (`std` 1.86). `pixel_10` and `pixel_36` sit where the ink is. Their standard deviations are 5.42 and 5.93, so they can help tell digits apart.

---

## Step 6: Check for missing values

```python
missing = df.isnull().sum()
print("\nMissing values per column (showing first 5):")
print(missing.head())
print(f"\nTotal missing values: {df.isnull().sum().sum()}")
```

```text
Missing values per column (showing first 5):
pixel_0    0
pixel_1    0
pixel_2    0
pixel_3    0
pixel_4    0
dtype: int64

Total missing values: 0
```

---

## Step 7: Add the completion message

```python
print("\n--- Shape, Statistics, and Missing Values — complete ---")
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_statistics.py](solution_statistics.py)) if anything looks different. It uses the same data and prints the same numbers. The solution also prints lines that start with `##SECTION:`. They are markers for the training portal.

---

## Where next

- **Read the lecture:** [Shape, Statistics, and Missing Values](lecture.md)
- **Solution script:** [solution_statistics.py](solution_statistics.py)
- **Next exercise:** [Class Balance & the Accuracy Trap](../3_class_balance/lecture.md)
- **Lesson index:** [Lesson 1.1: What is Machine Learning?](../../README.md)
