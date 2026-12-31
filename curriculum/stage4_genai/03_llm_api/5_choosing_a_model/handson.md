# Lab: Choosing a Model

You turn six scores into probabilities, roll the dice a thousand times, and then work out what a workload costs. This lab needs no key and calls no model, so the Run button of this site works too.

## Step 1: Turn scores into probabilities

Create `05_choosing_a_model.py` in the folder of this lab. The six scores are invented. They belong to the word after "Port 443 is open on the".

```python
import numpy as np
import matplotlib.pyplot as plt

WORDS = ["server", "firewall", "host", "gateway", "router", "moon"]
SCORES = np.array([4.0, 3.4, 2.8, 2.2, 1.6, -0.5])
TEMPERATURES = [0.2, 0.7, 1.0, 1.5]

def probabilities(scores, temperature):
    scaled = np.exp((scores - scores.max()) / temperature)
    return scaled / scaled.sum()

for t in TEMPERATURES:
    print(t, [f"{p:.1%}" for p in probabilities(SCORES, t)])
```

```text
0.2 ['95.0%', '4.7%', '0.2%', '0.0%', '0.0%', '0.0%']
0.7 ['58.3%', '24.7%', '10.5%', '4.5%', '1.9%', '0.1%']
1.0 ['47.2%', '25.9%', '14.2%', '7.8%', '4.3%', '0.5%']
1.5 ['37.4%', '25.1%', '16.8%', '11.3%', '7.6%', '1.9%']
```

The order of the tokens is the same in every line. A temperature of 0 would divide by zero, so programs treat it as "always take the first".

## Step 2: Draw 1,000 tokens

The seed fixes the dice, so your numbers match the ones here.

```python
rng = np.random.default_rng(42)
counts = {}
for t in TEMPERATURES:
    drawn = rng.choice(6, size=1000, p=probabilities(SCORES, t))
    counts[t] = np.bincount(drawn, minlength=6)
    print(t, counts[t])
```

At 0.2 you get `server` 950 times and three different words. At 1.5 all six appear, and `moon` comes up 18 times. Draw the four results:

```python
fig, axes = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True)
for ax, t in zip(axes, TEMPERATURES):
    ax.barh(WORDS[::-1], counts[t][::-1])
    ax.set_title(f"temperature {t}")
plt.show()
```

## Step 3: Cut off the tail with top p

Keep the most likely tokens until together they reach `top_p`, and drop the rest.

```python
def keep_top_p(probs, top_p):
    order = np.argsort(probs)[::-1]
    needed = np.searchsorted(np.cumsum(probs[order]), top_p) + 1
    kept = np.zeros_like(probs)
    kept[order[:needed]] = probs[order[:needed]]
    return kept / kept.sum()

print(keep_top_p(probabilities(SCORES, 1.0), 0.9).round(2))
```

With 0.9, `router` and `moon` are gone. With 0.5, only `server` and `firewall` are left.

## Step 4: Work out the cost

The workload: 10,000 alerts a day, 1,700 tokens in, 400 out. The three prices for a million tokens are invented.

```python
PRICES = {"large": (5.00, 25.00), "medium": (1.00, 5.00), "small": (0.10, 0.50)}

def per_day(price_in, price_out, tokens_in, tokens_out):
    return 10_000 * (tokens_in * price_in + tokens_out * price_out) / 1_000_000

for name, (price_in, price_out) in PRICES.items():
    plain = per_day(price_in, price_out, 1_700, 400) * 30
    thinking = per_day(price_in, price_out, 1_700, 400 + 1_500) * 30
    print(f"{name:<8}{plain:>10,.2f}{thinking:>12,.2f}")
```

```text
large     5,550.00   16,800.00
medium    1,110.00    3,360.00
small       111.00      336.00
```

These are dollars for 30 days, without and with 1,500 thinking tokens for each alert.

> **Tip:** Put in the prices from your provider's page and the numbers of a customer you know. Then halve the 400 output tokens and halve the 1,700 input tokens, one after the other. Which saves more?

Compare your file with [solution_choosing_a_model.py](solution_choosing_a_model.py). It does the same arithmetic with the same seed and prints tables.
