"""
Generate visuals for the Class Balance & Accuracy Trap lecture.
    python portal/static/lecture_assets/_generate_class_balance.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits

from _look import each_look, save

digits = load_digits()


# ── 1. Balanced digits class distribution ──────────────────────────────────
def draw_digits(P):
    counts = [int((digits.target == d).sum()) for d in range(10)]
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    ax.bar(range(10), counts, color=P.c1, width=0.72)
    for i, c in enumerate(counts):
        ax.text(i, c + 4, str(c), ha="center", fontsize=11, color=P.text)
    ax.set_xticks(range(10))
    ax.set_xlabel("Digit class")
    ax.set_ylabel("Number of samples")
    ax.set_ylim(0, max(counts) * 1.12)
    ax.set_yticks([0, 50, 100, 150])
    ax.grid(axis="x", visible=False)
    save(fig, "class_balance_digits", P)


# ── 2. Imbalanced security dataset (95 / 5) ────────────────────────────────
def draw_security(P):
    values = [9500, 500]
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    bars = ax.bar(["Normal", "Attack"], values, color=[P.c2, P.bad], width=0.5)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 200,
                f"{v:,}  ({v / sum(values):.0%})",
                ha="center", fontsize=12.5, fontweight="bold")
    ax.set_ylabel("Number of samples")
    ax.set_ylim(0, 11000)
    ax.set_yticks([0, 2500, 5000, 7500])
    ax.set_yticklabels(["0", "2,500", "5,000", "7,500"])
    ax.tick_params(axis="x", labelsize=12, labelcolor=P.text, length=0)
    ax.grid(axis="x", visible=False)
    save(fig, "class_balance_security", P)


# ── 3. The accuracy trap: confusion matrix of the "always Normal" model ────
def draw_trap(P):
    cm = np.array([[9500, 0], [500, 0]])  # rows = actual, cols = predicted
    labels = [["TN\n9,500", "FP\n0"], ["FN\n500", "TP\n0"]]
    fig, ax = plt.subplots(figsize=(6.0, 4.4))
    ax.imshow(cm, cmap=P.cmap(), vmin=0, vmax=10000, aspect="auto")
    ax.grid(False)
    ax.set_xticks([0, 1], ["predicted: normal", "predicted: attack"])
    ax.set_yticks([0, 1], ["actual: normal", "actual: attack"])
    ax.tick_params(length=0, labelsize=11, labelcolor=P.text)
    for i in range(2):
        for j in range(2):
            colour = P.card if cm[i, j] > 5000 else P.text
            ax.text(j, i, labels[i][j], ha="center", va="center",
                    fontsize=16, color=colour, fontweight="bold")
    ax.text(0, 1.36, "every attack missed", ha="center", va="center",
            fontsize=11, color=P.bad, fontweight="bold")
    for spine in ax.spines.values():
        spine.set_visible(True)
    ax.axhline(0.5, color=P.line_strong, linewidth=0.9)
    ax.axvline(0.5, color=P.line_strong, linewidth=0.9)
    ax.set_title('"Always predict Normal"\naccuracy = 95%   ·   recall = 0%')
    save(fig, "class_balance_trap", P)


for P in each_look():
    draw_digits(P)
    draw_security(P)
    draw_trap(P)

print("Wrote 3 class-balance images in both looks")
