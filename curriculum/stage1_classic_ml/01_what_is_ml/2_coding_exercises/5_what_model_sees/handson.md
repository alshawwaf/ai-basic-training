# Lab: Pixels Are Numbers

You set up Python, print one digit as numbers, and compare a 1 with a 7. The script you start here grows in two later steps of this lesson.

## 1. Set up Python once

A virtual environment keeps the libraries of this course apart from everything else on your computer. Open a terminal in a folder for your exercises and create one:

```bash
python -m venv .venv
```

Activate it. You repeat this line each time you open a new terminal:

| System | Command |
|:--|:--|
| Windows, PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows, cmd.exe | `.venv\Scripts\activate.bat` |
| macOS, Linux | `source .venv/bin/activate` |

The prompt now starts with `(.venv)`. Install the libraries for stages 1 and 2:

```bash
pip install pandas scikit-learn matplotlib seaborn
```

> **Tip:** If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again. If macOS or Linux does not know `python`, use `python3`. On Ubuntu and Debian, `sudo apt install python3-venv` adds the missing module.

## 2. Load the digits

Create a file `what_model_sees.py` and add:

```python
from sklearn.datasets import load_digits

digits = load_digits()
```

The images come with the library, so nothing is downloaded. The lab Dataset Shape looks at this object more closely.

## 3. Print one image as numbers

`digits.images[0]` is the first image, an 8 by 8 grid. `astype(int)` removes the decimal points. `{v:2d}` prints each number two characters wide, so the columns line up.

```python
image = digits.images[0].astype(int)
print(f"Image index 0 — label: {digits.target[0]}")
for row in image:
    print("  ".join(f"{v:2d}" for v in row))
```

Run it with `python what_model_sees.py`. You should see:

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

Find the hollow middle of the 0. It is the block of zeros in columns 3 and 4.

## 4. Compare a 1 with a 7

`digits.target == digit` keeps the images with that label, and `[0]` takes the first of them. Add:

```python
for digit in [1, 7]:
    example = digits.images[digits.target == digit][0].astype(int)
    print(f"\n--- Digit {digit} ---")
    for row in example:
        print("  ".join(f"{v:2d}" for v in row))
```

Run it again. This 1 is thick from top to bottom. The 7 has a wide top row, and its stroke moves to the left in the last rows.

Now try to write one rule, such as "if the value in row 0, column 5 is above 10, it is a 7". Test it in your head on both grids, then on a 7 from the Explore page. Rules like this break quickly, which is why we let a model find them.

## Compare with the solution

You have built the first two parts of the solution file, the raw grid and the comparison of 1 and 7. The rest follows in Pixel Importance and Model's Eye View. The solution also prints lines that start with `##SECTION:`. They only divide its output into parts.
