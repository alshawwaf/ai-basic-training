# Lab: Model's Eye View

You print an image the way the model receives it and put it next to a network connection. Then you finish the script from Pixels Are Numbers.

## 1. Open your script

Open `what_model_sees.py`. If you do not have it, these lines are enough for this lab:

```python
from sklearn.datasets import load_digits

digits = load_digits()
```

## 2. Print the row the model gets

This part is not in the solution file. It shows that the grid and the flat row hold the same numbers:

```python
grid = digits.images[0]
flat = digits.data[0]
print(flat.astype(int))
print(grid.shape, "->", flat.shape)
print("Same numbers:", (grid.reshape(64) == flat).all())
```

```text
[ 0  0  5 13  9  1  0  0  0  0 13 15 10 15  5  0  0  3 15  2  0 11  8  0
  0  4 12  0  0  8  8  0  0  5  8  0  0  9  8  0  0  4 11  0  1 12  7  0
  0  2 14  5 10 12  0  0  0  0  6 13 10  0  0  0]
(8, 8) -> (64,)
Same numbers: True
```

The output breaks the line only to fit the screen. For the model it is one row. Cover the label and ask a colleague which digit this is.

## 3. Put a connection next to it

Now the comparison that carries this lesson over to security. Add it at the end of the file:

```python
print("\n=== Security Feature Analogy ===")
print("Digits:   [0, 0, 5, 13, 9, ...]  <- pixel brightnesses")
print("Network:  [1048576, 443, 0.24, 2, 14, ...]  <- bytes, port, duration, flags ...")
print("Same structure. Same algorithms. Different domain.")
```

The values of the connection are invented. Look at how far apart they are: a million bytes next to a duration of 0.24 seconds. The digits never have this problem, because all pixels run from 0 to 16. Real logs nearly always do.

## 4. Write your own row

Before you finish, take a product you know well and write one row for it as a comment. Use five features at most, and add the label:

```python
# Mail:  [links, attachments, sender age in days, ...]  -> phishing or not
```

For each feature ask two questions. Can you get it from the logs the customer already has? And could an attacker change it without effort?

## 5. Finish the script

```python
print("\nDone: you looked at the digits as numbers, the way a model receives them.")
```

This lesson leaves you with five scripts: `what_model_sees.py`, `visualise.py`, `loading_data.py`, `digit_statistics.py` and `class_balance.py`. Keep them. The first lines of each are a good start for any new dataset.

## Compare with the solution

Parts 3 and 5 are the last section of the solution file. Run it once from start to end and compare it with your own script.
