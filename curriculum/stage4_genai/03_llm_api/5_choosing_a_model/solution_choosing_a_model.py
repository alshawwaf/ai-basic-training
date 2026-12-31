# Choosing a Model
#
# Shows with plain arithmetic what the setting "temperature" does to the choice
# of the next token, and what a workload costs at three price points.
# No key, no model and no network: this script never calls an API.

import numpy as np
import matplotlib.pyplot as plt

# ============================================================
#   TASK 1: From scores to probabilities
# ============================================================
print("=" * 60)
print("  TASK 1: From Scores to Probabilities")
print("=" * 60)

# A model gives every token in its vocabulary a score. Here are six invented
# scores for the word after "Port 443 is open on the".
WORDS = ["server", "firewall", "host", "gateway", "router", "moon"]
SCORES = np.array([4.0, 3.4, 2.8, 2.2, 1.6, -0.5])
TEMPERATURES = [0.2, 0.7, 1.0, 1.5]


def probabilities(scores, temperature):
    """Softmax: divide by the temperature, then make the results add up to 1."""
    scaled = np.exp((scores - scores.max()) / temperature)
    return scaled / scaled.sum()


print('\nText so far: "Port 443 is open on the ..."\n')
print("Temperature " + "".join(f"{t:>10}" for t in WORDS))
for temperature in TEMPERATURES:
    row = probabilities(SCORES, temperature)
    print(f"{temperature:<12}" + "".join(f"{p:>10.1%}" for p in row))

print("\nThe order never changes. Only the distance between the tokens does.")


# ============================================================
#   TASK 2: Draw 1,000 tokens at each temperature
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: Draw 1,000 Tokens")
print("=" * 60)

rng = np.random.default_rng(42)     # a fixed seed: the same dice on every run
DRAWS = 1000
counts = {}

print("\nTemperature " + "".join(f"{t:>10}" for t in WORDS))
for temperature in TEMPERATURES:
    drawn = rng.choice(len(WORDS), size=DRAWS, p=probabilities(SCORES, temperature))
    counts[temperature] = np.bincount(drawn, minlength=len(WORDS))
    print(f"{temperature:<12}" + "".join(f"{n:>10}" for n in counts[temperature]))

moon = counts[1.5][WORDS.index("moon")]
print(f"\nAt 1.5 the nonsense word 'moon' came up {moon} times in {DRAWS:,} draws.")
print("One answer has hundreds of draws, so a rare slip becomes a likely one.")

fig, axes = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True)
for ax, temperature in zip(axes, TEMPERATURES):
    ax.barh(WORDS[::-1], counts[temperature][::-1], color="#6548CF")
    ax.set_title(f"temperature {temperature}")
    ax.set_xlim(0, DRAWS)
    ax.set_xlabel("times drawn")
    for y, n in enumerate(counts[temperature][::-1]):
        ax.text(n + 15, y, str(n), va="center", fontsize=9)
fig.suptitle("1,000 draws of the next token")
fig.tight_layout()
plt.show()


# ============================================================
#   TASK 3: Top p cuts off the tail
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Top p Cuts Off the Tail")
print("=" * 60)


def keep_top_p(probs, top_p):
    """Keep the most likely tokens until together they reach top_p."""
    order = np.argsort(probs)[::-1]
    needed = np.searchsorted(np.cumsum(probs[order]), top_p) + 1
    kept = np.zeros_like(probs)
    kept[order[:needed]] = probs[order[:needed]]
    return kept / kept.sum()


probs = probabilities(SCORES, 1.0)
for top_p in (1.0, 0.9, 0.5):
    row = keep_top_p(probs, top_p)
    left = [f"{t} {p:.0%}" for t, p in zip(WORDS, row) if p > 0]
    print(f"top_p {top_p}: {', '.join(left)}")


# ============================================================
#   TASK 4: What a workload costs
# ============================================================
print("\n" + "=" * 60)
print("  TASK 4: What a Workload Costs")
print("=" * 60)

# Invented prices in dollars per million tokens: (input, output).
# Real ones are on the vendor's price page, and they change.
PRICES = {"large": (5.00, 25.00), "medium": (1.00, 5.00), "small": (0.10, 0.50)}

ALERTS_PER_DAY = 10_000
TOKENS_IN = 1_700          # the prompt with one report of about 1,000 words
TOKENS_OUT = 400           # the answer you read
TOKENS_THINKING = 1_500    # hidden work before the answer, billed as output


def cost_per_day(price_in, price_out, tokens_in, tokens_out):
    dollars = tokens_in * price_in + tokens_out * price_out
    return ALERTS_PER_DAY * dollars / 1_000_000


print(f"\n{ALERTS_PER_DAY:,} alerts a day, {TOKENS_IN:,} tokens in, {TOKENS_OUT} out")
print(f"{'Model':<10}{'per day':>12}{'30 days':>12}{'30 days with thinking':>24}")
for name, (price_in, price_out) in PRICES.items():
    plain = cost_per_day(price_in, price_out, TOKENS_IN, TOKENS_OUT)
    thinking = cost_per_day(price_in, price_out, TOKENS_IN, TOKENS_OUT + TOKENS_THINKING)
    print(f"{name:<10}{plain:>12,.2f}{plain * 30:>12,.2f}{thinking * 30:>24,.2f}")

print("\nThe small model costs a fiftieth of the large one. Thinking costs more than")
print("the answer. Test on your own cases whether you need either of them.")

print("\nDone: you turned scores into choices and tokens into dollars.")
