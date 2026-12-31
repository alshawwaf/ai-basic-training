"""
Generate the pictures of the lecture "Choosing a Model" (lesson 4.3), each one
twice: "mc_x.png" for the light look and "mc_x.dark.png" for the dark one.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s4_03_choice.py

The six scores are those of the lab. Colours and saving come from _look.py.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from _look import each_look, save

WORDS = ["server", "firewall", "host", "gateway", "router", "moon"]
SCORES = np.array([4.0, 3.4, 2.8, 2.2, 1.6, -0.5])


def probabilities(temperature):
    scaled = np.exp((SCORES - SCORES.max()) / temperature)
    return scaled / scaled.sum()


def draw_temperature(P):
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.3), sharey=True)
    names = ["0.2: almost fixed", "1.0: as trained", "1.5: more daring"]
    for ax, temperature, name in zip(axes, (0.2, 1.0, 1.5), names):
        p = probabilities(temperature) * 100
        colours = [P.c1] * 5 + [P.c3]
        ax.barh(range(6), p, color=colours, height=0.62)
        for y, value in enumerate(p):
            text = f"{value:.0f}%" if value >= 1 else ("<1%" if value >= 0.05 else "0%")
            ax.text(value + 3, y, text, va="center", fontsize=10, color=P.text)
        ax.set_yticks(range(6), WORDS)
        ax.set_ylim(5.6, -0.6)
        ax.set_xlim(0, 125)
        ax.set_xticks([])
        ax.grid(False)
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(length=0, labelsize=11)
        ax.tick_params(axis="y", labelcolor=P.text)
        ax.set_title(name, fontsize=11.5, loc="left")
    fig.tight_layout(w_pad=1.2)
    save(fig, "mc_temperature", P)


def draw_order(P):
    fig = plt.figure(figsize=(6.6, 3.3))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 66)
    ax.set_ylim(33, 0)
    ax.axis("off")
    steps = [("1  Better prompt", "changes the\ninstructions", "minutes", P.c1),
             ("2  Retrieval", "adds your facts\nto the prompt", "days", P.c2),
             ("3  Fine-tuning", "changes the habits\nof the model", "weeks, and again\nfor each new model", P.c3)]
    for i, (title, what, effort, colour) in enumerate(steps):
        x, top = 1 + i * 22.2, 17 - i * 7.5
        ax.add_patch(FancyBboxPatch((x, top), 19.6, 32 - top, boxstyle="round,pad=0,rounding_size=1.0",
                                    facecolor=P.soft(colour, 0.16), edgecolor=colour, linewidth=1.6))
        ax.text(x + 9.8, top + 2.8, title, color=P.text, fontsize=12.5, fontweight="bold", ha="center", va="center")
        ax.text(x + 9.8, top + 7.2, what, color=P.dim, fontsize=10.5, ha="center", va="center", linespacing=1.35)
        ax.text(x + 9.8, 29.3 if i < 2 else 28.4, effort, color=P.text, fontsize=10.5, ha="center", va="center", linespacing=1.35)
        if i < 2:
            ax.add_patch(FancyArrowPatch((x + 9.8, top - 0.8), (x + 21.6, top - 5.2), arrowstyle="-|>", mutation_scale=15,
                                         color=P.faint, linewidth=1.8, connectionstyle="arc3,rad=-0.3", shrinkA=0, shrinkB=0))
    ax.text(8.5, 4, "go on only if your\ntest cases still fail", color=P.dim, fontsize=10.5, ha="center", va="center", linespacing=1.35)
    save(fig, "mc_order", P)


for P in each_look():
    draw_temperature(P)
    draw_order(P)
print("4 pictures written")
