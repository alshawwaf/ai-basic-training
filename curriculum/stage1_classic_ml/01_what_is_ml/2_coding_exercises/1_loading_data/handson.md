# Lab: Dataset Shape

You load the digits, read their shape, turn them into a table with names and look at one sample. If Python is not set up yet, do part 1 of the lab Pixels Are Numbers first.

## 1. Load the dataset

Create a file `loading_data.py`:

```python
import pandas as pd
from sklearn.datasets import load_digits

digits = load_digits()

print("Dataset loaded.")
print(f"Type: {type(digits)}")
print(f"Fields available: {list(digits.keys())}")
```

Run it with `python loading_data.py`:

```text
Dataset loaded.
Type: <class 'sklearn.utils._bunch.Bunch'>
Fields available: ['data', 'target', 'frame', 'feature_names', 'target_names',
                   'images', 'DESCR']
```

On your screen the list of fields is one line. `data`, `target`, `images` and `DESCR` are the four you will use. A `NameError` for `digits` means that a later line runs before `load_digits()`.

## 2. Read the shape of features and labels

`.shape` gives the size, rows first:

```python
print(f"Features (X) shape: {digits.data.shape}")
print(f"Labels   (y) shape: {digits.target.shape}")
```

```text
Features (X) shape: (1797, 64)
Labels   (y) shape: (1797,)
```

There are 1,797 images with 64 pixels each, and one label for each image. The comma in `(1797,)` is how Python writes a list with one dimension. The two arrays belong together row by row.

## 3. Make a table with names

```python
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target

preview_cols = ["pixel_21", "pixel_28", "pixel_36", "pixel_43", "target"]
print("\nFirst 5 rows (selected columns):")
print(df[preview_cols].head().to_string())
print(f"\nFull DataFrame shape: {df.shape}")
print(f"Columns: pixel_0 ... pixel_63, target  ({df.shape[1]} total)")
```

All 65 columns would flood the screen, so you print four pixels and the label. These four lie in the middle rows, where the ink is. The corners would show almost only zeros.

```text
First 5 rows (selected columns):
   pixel_21  pixel_28  pixel_36  pixel_43  target
0      11.0       0.0       0.0       0.0       0
1       6.0      16.0      16.0      16.0       1
2      16.0      15.0      15.0      16.0       2
3       0.0      11.0      12.0       0.0       3
4       2.0       0.0       0.0      16.0       4

Full DataFrame shape: (1797, 65)
Columns: pixel_0 ... pixel_63, target  (65 total)
```

If you see `(1797, 64)`, the line that adds `target` is missing or comes too late. That is also the reason for a `KeyError: 'target'`.

## 4. Look at one sample

`digits.data[0, :10]` means row 0, and the columns before number 10.

```python
print(f"\nFirst sample — label: {digits.target[0]}")
print(f"First 10 pixel values: {digits.data[0, :10]}")

print("\nDone: you loaded the digits and checked the shape of the table.")
```

```text
First sample — label: 0
First 10 pixel values: [ 0.  0.  5. 13.  9.  1.  0.  0.  0.  0.]
```

These are the first row of the grid you printed in Pixels Are Numbers and the start of the second row, now in one line.

## 5. Optional: ask the table a question

This part is not in the solution file. Count the images of a 3, then look at the last sample:

```python
print(len(df[df["target"] == 3]))   # 183
print(digits.target[1796])          # 8
```

Now ask for sample 1797 and read the error. With 1,797 samples the last number is 1796.

## Compare with the solution

The solution loads the same data and prints the same values. Lines that start with `##SECTION:` only divide its output into parts.
