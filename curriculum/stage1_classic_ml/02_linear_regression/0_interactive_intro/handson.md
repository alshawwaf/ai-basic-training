# Lab: What Is a Model?

You play the algorithm: first with two sliders in a window, then with a few lines of Python. At the end you know what the computer does better than you, and why.

## Step 1: Start the script

The script opens a window, so run it in a terminal on your own computer. Go to the main folder of the project and type:

```bash
cd curriculum/stage1_classic_ml/02_linear_regression/0_interactive_intro
python explore_model_knobs.py
```

You see 500 measurements of a web server, a red line and two sliders. The line starts at weight 0.50 and bias 120. The title shows its error: RMSE = 89.2 ms.

If the script stops with `Non-interactive matplotlib backend detected`, you started it in a place without a screen, such as a container. Use a normal terminal.

## Step 2: Beat the starting line

Move **weight** until the line is as steep as the cloud. Then move **bias** until it runs through the middle. Go back and forth between the two, because each one shifts the best value of the other. Write down your lowest RMSE.

Below 20 ms is good. Below 16 ms is excellent.

## Step 3: Let the algorithm do it

Click **Let the algorithm do it**. The sliders jump, and the terminal prints:

```text
Algorithm picked   w = 1.8177   b = 28.3058
```

The RMSE is now 15.1 ms. Move either slider a little: the error can only rise. **Reset to random** gives you a new start.

These numbers differ a little from the 1.82 and 28.07 in the next steps. This script fits all 500 rows, and the later labs fit only 400.

## Step 4: Do the same in code

Create a file `00_model_by_hand.py` and copy this into it. It uses the same data as the window.

```python
import numpy as np
from sklearn.linear_model import LinearRegression

np.random.seed(42)
rps = np.random.uniform(5, 200, 500)
ms = 1.8 * rps + 30 + np.random.normal(0, 15, 500)

def rmse(weight, bias):
    return np.sqrt(np.mean((ms - (weight * rps + bias)) ** 2))

print(f"Start line:  {rmse(0.5, 120):.1f} ms")
print(f"My line:     {rmse(1.7, 40):.1f} ms")   # put your own numbers here

model = LinearRegression().fit(rps.reshape(-1, 1), ms)
print(f"Best line:   {rmse(model.coef_[0], model.intercept_):.1f} ms")
```

Replace 1.7 and 40 with the values you found by hand. The output shows how close you came:

```text
Start line:  89.2 ms
My line:     16.5 ms
Best line:   15.1 ms
```

## Step 5: Say it in plain words

Explain the two numbers in one sentence each, as if to an analyst who watches this server. Compare with this version: "Without traffic the server answers in about 28 ms. Each extra request per second adds about 1.8 ms."

The Compare tab shows the script behind the window. Look for `on_fit`: the whole algorithm is one call to `model.fit()`.
