# Lab: Useless Pixels

You check the size and the value range of the data, find a pixel that never changes and look for missing values. These are the first lines to run on any new dataset.

## 1. Load the digits as a table

Create a file `digit_statistics.py`. Do not call it `statistics.py`: Python has a module of that name, and your file would get in its way.

```python
import pandas as pd
from sklearn.datasets import load_digits

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
```

## 2. Check the size and the classes

```python
print(f"Samples  : {digits.data.shape[0]}")
print(f"Features : {digits.data.shape[1]}")
print(f"Classes  : {digits.target_names}")
```

```text
Samples  : 1797
Features : 64
Classes  : [0 1 2 3 4 5 6 7 8 9]
```

These three lines answer the first question about any new file: did I load what I expected? If you count on 1,797 rows and see 1,000, an export limit cut your data, and no later step will tell you.

## 3. Check the value range

`digits.data.min()` looks at the whole array and returns one number. `df.min()` would return one number for each column.

```python
print(f"\nPixel value range: min={int(digits.data.min())}, max={int(digits.data.max())}")
print("(0 = white background, 16 = maximum ink density)")
```

```text
Pixel value range: min=0, max=16
(0 = white background, 16 = maximum ink density)
```

The range fits what we know about the pixels. In a log, a duration of -1 or a port of 70,000 would show up here.

## 4. Find the column that never changes

`describe()` calculates the usual figures for each column. Five columns are enough to see the idea:

```python
subset = df[["pixel_0", "pixel_10", "pixel_36", "pixel_63", "target"]]
print("\nSummary statistics:")
print(subset.describe().round(2))
```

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

Read the row `std`. `pixel_0` has 0, so it is the same in every image. `pixel_63` is quiet: even its 75% value is 0, and only 6 in 100 images have ink there. `pixel_10` and `pixel_36` lie where people write.

## 5. Look for missing values

`isnull()` marks the gaps, and `sum()` counts them for each column. A second `sum()` adds up the columns.

```python
missing = df.isnull().sum()
print("\nMissing values per column (showing first 5):")
print(missing.head())
print(f"\nTotal missing values: {df.isnull().sum().sum()}")

print("\nDone: you read the statistics of the pixels and found no missing values.")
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

A total of 0 is a luxury. Expect gaps in the first log export you receive.

## 6. Optional: list all quiet pixels

This part is not in the solution file. It sorts all pixels by their spread:

```python
spread = df.drop(columns=["target"]).std().sort_values()
print(spread.head(5).round(2))
print((spread < 0.5).sum())   # 12
```

The first three are `pixel_0`, `pixel_32` and `pixel_39`, all with 0. Compare the 12 with the grid on the Explore page when its slider stands at 0.5.

## Compare with the solution

The solution prints the same figures as parts 2 to 5. Lines that start with `##SECTION:` only divide its output into parts.
