# Lab: Class Balance

You count the samples of each digit, calculate the imbalance ratio and draw a bar chart in the terminal. The next step, Accuracy Trap, adds to the same file.

## 1. Load the digits as a table

Create a file `class_balance.py`:

```python
import sys
import pandas as pd
from sklearn.datasets import load_digits

# Some Windows terminals cannot print the bars below without this
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
```

## 2. Count the samples of each class

`value_counts()` counts, and `sort_index()` puts the digits in order from 0 to 9. Without it the largest class would come first.

```python
counts = df["target"].value_counts().sort_index()
print("Samples per class:")
print(counts)
```

```text
Samples per class:
target
0    178
1    182
2    177
3    183
4    181
5    182
6    181
7    179
8    174
9    180
Name: count, dtype: int64
```

## 3. Calculate the ratio

```python
majority = counts.max()
minority = counts.min()
ratio = majority / minority

print(f"\nMajority class: {majority} samples")
print(f"Minority class: {minority} samples")
print(f"Imbalance ratio: {ratio:.2f} : 1")
print("This dataset is well balanced.")
```

```text
Majority class: 183 samples
Minority class: 174 samples
Imbalance ratio: 1.05 : 1
This dataset is well balanced.
```

The last sentence is fixed text, so it would also appear with a ratio of 100 to 1. Read the number, not the sentence. With two classes, such as normal and attack, the same four lines work without a change.

## 4. Draw the bars

Each bar is 40 characters wide at most. The largest class fills it, and the others are scaled to match.

```python
BAR_WIDTH = 40
max_count = counts.max()
print("\nClass distribution:")
for label, count in counts.items():
    filled = round(count / max_count * BAR_WIDTH)
    bar = "█" * filled + "░" * (BAR_WIDTH - filled)
    print(f"{label} | {bar} ({count})")
```

The first three of the ten lines:

```text
Class distribution:
0 | ███████████████████████████████████████░ (178)
1 | ████████████████████████████████████████ (182)
2 | ███████████████████████████████████████░ (177)
```

All ten bars are nearly full, which is the same message as the ratio of 1.05. The chart becomes useful with more classes or a customer's data. A class that is almost missing catches the eye at once, while a column of numbers hides it.

## 5. Optional: make it unbalanced

This part is not in the solution file. Keep only nine images of the digit 5, as the slider on the Explore page does at 95%, and count again:

```python
fives = df[df["target"] == 5].head(9)
rare = pd.concat([df[df["target"] != 5], fives])
c = rare["target"].value_counts()
print(f"{c.max() / c.min():.1f} : 1")   # 20.3 : 1
```

What would a detector score that always says "not a 5"? Work it out with `1 - 9 / len(rare)`. The answer, 99.4%, is the subject of the next step.

## Compare with the solution

You have built two of the three parts of the solution file: the counts with the ratio, and the bar chart. The part between them, the security scenario, follows in the next step.
