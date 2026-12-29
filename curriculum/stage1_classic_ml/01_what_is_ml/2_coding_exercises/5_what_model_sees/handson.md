# Lab — What the Model Actually Sees

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `05_what_model_sees.py` in this folder.

---

## Step 2: Add the imports and setup

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
```

---

## Step 3: Print one image as its raw 8x8 number grid

The model never sees a picture — it sees a flat row of numbers. `f"{v:2d}"` formats an integer as exactly 2 characters wide so columns align. Add this to your file:

```python
image = digits.images[0].astype(int)
print(f"Image index 0 — label: {digits.target[0]}")
for row in image:
    print("  ".join(f"{v:2d}" for v in row))
```

Run your file. You should see:

```text
Image index 0 — label: 0
 0   0   5  13   9   1   0   0
 0   0  13  15  10  15   5   0
 0   3  15   2   0  11   8   0
 0   4  12   0   0   8   8   0
 0   5   8   0   0   9   8   0
 0   4  11   0   1  12   7   0
 0   2  14   5  10  12   0   0
 0   0   6  13  10   0   0   0
```

---

## Step 4: Print examples of digit 1 and digit 7 as number grids

These two digits look alike to a person. Printing their numbers one after the other shows where they differ. Add this to your file:

```python
for digit in [1, 7]:
    example = digits.images[digits.target == digit][0].astype(int)
    print(f"\n--- Digit {digit} ---")
    for row in example:
        print("  ".join(f"{v:2d}" for v in row))
```

Run your file and look for which rows differ between 1 and 7. In these two samples the 1 is thick from top to bottom, while the 7 has a wide top row and a stroke that moves left in the last rows.

---

## Step 5: Find the most informative pixels

Correlation shows which features rise or fall in a straight line with the target. It is a quick first filter. Add this to your file:

```python
correlations = df.corr()["target"].abs().drop("target").sort_values(ascending=False)
print("\nTop 10 pixels most correlated with digit label:")
print(correlations.head(10).round(2))
```

Run your file. You should see:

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

Even the best pixel reaches only 0.39. No single pixel predicts the digit, so the model has to combine many of them. The digit label is also a category, not a quantity, so a low value here does not prove that a pixel is useless. The lecture shows an example.

---

## Step 6: Print the security analogy

Add this to your file:

```python
print("\n=== Security Feature Analogy ===")
print("Digits:   [0, 0, 5, 13, 9, ...]  <- pixel brightnesses")
print("Network:  [1048576, 443, 0.24, 2, 14, ...]  <- bytes, port, duration, flags ...")
print("Same structure. Same algorithms. Different domain.")
```

---

## Step 7: Add the completion message

```python
print("\n--- What the Model Actually Sees — complete ---")
print("You have completed all 5 hands-on labs for Lesson 1.1.")
print("")
print("Next steps:")
print("  1. Open the matching solution file to compare your code")
print("  2. Read the theory notes: README.md")
print("  3. Move to Lesson 1.2: ../../../02_linear_regression/")
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_what_model_sees.py](solution_what_model_sees.py)) if anything looks different. It uses the same data and prints the same numbers. The solution also prints lines that start with `##SECTION:`. They are markers for the training portal.

---

## Where next

- **Read the lecture:** [What the Model Actually Sees](lecture.md)
- **Solution script:** [solution_what_model_sees.py](solution_what_model_sees.py)
- **Next lesson:** [Lesson 1.2: Linear Regression](../../../02_linear_regression/README.md)
- **Lesson index:** [Lesson 1.1: What is Machine Learning?](../../README.md)
