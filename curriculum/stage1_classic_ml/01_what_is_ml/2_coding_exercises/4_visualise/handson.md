# Lab: Spot the Difference

You draw the digits, look at how much two examples of one digit differ, and calculate the ten average images. Then you check which pairs are hard to tell apart.

## 1. Load the digits

Create a file `visualise.py`:

```python
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits

digits = load_digits()
```

matplotlib is the drawing library. `plt.subplots(2, 3)` gives you a figure with empty panels, and you reach each panel through its row and column.

<div class="lecture-visual">
  <img src="/static/lecture_assets/subplots_grid.png" alt="A grid of two rows and three columns of empty panels, labelled axes[0][0] to axes[1][2]">
  <div class="vis-caption">The empty panels of <code>plt.subplots(2, 3)</code>. With only one row, a single number is enough: <code>axes[0]</code>, <code>axes[1]</code> and so on.</div>
</div>

## 2. Draw one example of each digit

`imshow` paints a grid of numbers as an image. `gray_r` makes high values dark, like ink on paper. `axis("off")` hides the rulers.

```python
fig, axes = plt.subplots(1, 10, figsize=(18, 2))
fig.suptitle("One example of each digit class (0-9)", fontsize=12)
for digit in range(10):
    ax = axes[digit]
    sample = digits.images[digits.target == digit][0]
    ax.imshow(sample, cmap="gray_r")
    ax.set_title(str(digit))
    ax.axis("off")
plt.tight_layout()
plt.show()
```

Run the file. A window opens with ten digits in a row. Close it to let the script go on.

## 3. Draw two examples of each digit

Now `axes` has two rows. `zip` pairs each row of panels with one of the two samples.

```python
fig, axes = plt.subplots(2, 10, figsize=(18, 4))
fig.suptitle("Two examples of each digit class (0-9)", fontsize=12)
for digit in range(10):
    samples = digits.images[digits.target == digit]
    for row_idx, sample in zip(axes, samples[:2]):
        row_idx[digit].imshow(sample, cmap="gray_r")
        row_idx[digit].set_title(str(digit))
        row_idx[digit].axis("off")

plt.tight_layout()
plt.savefig("sample_digits.png")
plt.show()
```

Look down each column. The two writers rarely agree, and the model has to cope with both. An `IndexError` here usually means `axes[digit]` was used where `row_idx[digit]` belongs.

## 4. Calculate the average images

`mean(axis=0)` averages over all images of a digit and keeps the 8 by 8 grid.

```python
fig, axes = plt.subplots(1, 10, figsize=(18, 2))
fig.suptitle("Average image per digit class", fontsize=12)
for digit, ax in enumerate(axes):
    mean_image = digits.images[digits.target == digit].mean(axis=0)
    ax.imshow(mean_image, cmap="gray_r")
    ax.set_title(str(digit))
    ax.axis("off")

plt.tight_layout()
plt.savefig("average_digits.png")
plt.show()

print("\nDone: you drew every digit, a second example of each and the average images.")
```

Compare the ten averages. The 0 stays sharp, because people write it in much the same way. The blurred ones, such as the 9, have more variety behind them. Which two would you find hardest to tell apart with half-closed eyes?

Save before you show. After the window has closed, the saved picture can be empty.

## 5. Optional: rank the pairs

This part is not in the solution file. It measures what your eye guessed:

```python
from itertools import combinations

means = [digits.images[digits.target == d].mean(axis=0) for d in range(10)]
pairs = [(abs(means[a] - means[b]).mean(), a, b) for a, b in combinations(range(10), 2)]
for diff, a, b in sorted(pairs)[:3]:
    print(f"{a} and {b}: {diff:.2f}")
```

```text
3 and 9: 1.59
1 and 8: 1.70
8 and 9: 1.77
```

## Compare with the solution

The solution draws the same three figures and saves the same two files in the folder you run it from. Its pandas import and its DataFrame are not needed for the drawings.
