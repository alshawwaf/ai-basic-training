# Lab: Pixel Importance

You rank all 64 pixels by their link to the digit, and then find a good pixel that the ranking misses.

## 1. Prepare the table

Open `what_model_sees.py` from the lab Pixels Are Numbers. Its first lines should now read as below. If you do not have the file, start a new one with them.

```python
import pandas as pd
from sklearn.datasets import load_digits

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
```

The table is new. It holds the 64 pixels and, as the last column, the label.

## 2. Rank the pixels

`df.corr()` compares every column with every other one. You need only the column `target`. `abs()` drops the sign, and `drop("target")` removes the comparison of the label with itself, which is always 1.

```python
correlations = df.corr()["target"].abs().drop("target").sort_values(ascending=False)
print("\nTop 10 pixels most correlated with digit label:")
print(correlations.head(10).round(2))
```

Add it at the end of the file and run it:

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

The best pixel reaches 0.39 and the tenth only 0.20. The heading in the output says "most correlated", not "most useful". The next part shows the difference.

## 3. Optional: find what the ranking misses

This part and the next are not in the solution file. Look up `pixel_43`, then its average for each digit:

```python
print(round(correlations["pixel_43"], 2))               # 0.01
print(df.groupby("target")["pixel_43"].mean().round(1))
```

The averages run from 0.6 for a 9 to 12.4 for a 4. A pixel with almost no correlation separates these two digits very well. The label is a name here, not an amount, and a straight line cannot see that.

`print(correlations.tail(3))` shows another surprise: `NaN` for pixels 0, 32 and 39. They never change, so there is no correlation to calculate.

## 4. Optional: draw the heat map

```python
import matplotlib.pyplot as plt

values = df.drop(columns=["target"]).corrwith(df["target"]).abs().values
plt.imshow(values.reshape(8, 8), cmap="viridis")
plt.colorbar(label="Correlation with the digit")
plt.show()
```

`reshape(8, 8)` turns the flat row back into the grid. The three empty cells are the pixels that never change. They can also cause a warning about a division, which you can ignore.

## Compare with the solution

Part 2 is the third section of the solution file, "Pixels most correlated with the label". Your ten values should be the same as there. The last section follows in Model's Eye View.
