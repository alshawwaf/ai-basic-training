# Lab: Train / Test Split

You score a model twice: first on the rows it was trained on, then on rows it has never seen. Add each block to the same file and run the file after each step.

## Step 1: Set up the data

Create a file `02_train_test_split.py`:

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

np.random.seed(42)
n = 500
requests_per_second = np.random.uniform(5, 200, n)
response_time_ms = 1.8 * requests_per_second + 30 + np.random.normal(0, 15, n)
df = pd.DataFrame({
    "requests_per_second": requests_per_second,
    "response_time_ms": response_time_ms
})
X = df[["requests_per_second"]]
y = df["response_time_ms"]
```

The double brackets in `X` matter. scikit-learn expects a table with rows and columns. With single brackets you get the error `Expected 2D array, got 1D array`.

## Step 2: Score the wrong way

Here the model is scored on the rows it learned from:

```python
print("=" * 60)
print("TASK 1 — Evaluating on training data (WRONG)")
print("=" * 60)

model = LinearRegression()
model.fit(X, y)
r2 = model.score(X, y)
print(f"R² on full dataset (train=test): {r2:.3f}")
```

The result is 0.980. It looks great, and it tells you nothing about new data.

## Step 3: Split the rows

`train_test_split` shuffles the rows and returns four pieces: the inputs and the answers, each for training and for the test. Their order in the line is fixed, so do not swap them.

```python
print("\n" + "=" * 60)
print("TASK 2 — Train/test split shapes")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"X_train: {X_train.shape}   y_train: {y_train.shape}")
print(f"X_test:  {X_test.shape}    y_test:  {y_test.shape}")
total = len(X_train) + len(X_test)
print(f"Total rows: {total} {'✓' if total == 500 else '✗'}")
```

You should see 400 training rows, 100 test rows and a total of 500. If you leave out `random_state`, you get other rows and slightly other scores on each run.

## Step 4: Compare the two scores

Train a fresh model on the 400 training rows only. The first model has already seen all 500 rows, so it cannot take an honest test any more. Then score the new model on both groups:

```python
print("\n" + "=" * 60)
print("TASK 3 — Train vs Test R²")
print("=" * 60)

model2 = LinearRegression()
model2.fit(X_train, y_train)
train_r2 = model2.score(X_train, y_train)
test_r2  = model2.score(X_test,  y_test)
print(f"Training R²: {train_r2:.3f}")
print(f"Test R²:     {test_r2:.3f}")
print(f"Gap (overfit indicator): {abs(train_r2 - test_r2):.3f}")

print("\nDone: you split the data and scored the model on rows it had not seen.")
```

```text
Training R²: 0.980
Test R²:     0.979
Gap (overfit indicator): 0.002
```

The script subtracts first and rounds afterwards, so the gap is 0.002 and not 0.001. It is tiny, because a line with two numbers cannot memorise 400 rows. The wrong way did no harm here, but you know that only because you checked.

## Step 5: See a model memorise

Extra task, not in the solution. This model answers with the closest training row:

```python
from sklearn.neighbors import KNeighborsRegressor

copycat = KNeighborsRegressor(n_neighbors=1).fit(X_train, y_train)
print(f"Copycat, training R²: {copycat.score(X_train, y_train):.3f}")
print(f"Copycat, test R²:     {copycat.score(X_test, y_test):.3f}")
```

It scores a perfect 1.000 on the training rows and 0.957 on the test rows. The line scored 0.980 and 0.979. On training scores alone, you would have picked the wrong model.
