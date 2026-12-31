"""
Generate the pictures of the lecture "Can You Trust This Model?" (lesson 4.2),
each one twice: "mt_x.png" for the light look and "mt_x.dark.png" for the dark one.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s4_02_trust.py

The byte counts are those of the small files that the lab writes. Colours and
saving come from _look.py.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from _look import each_look, save

WIDTH = 6.6                 # inches: 920 px, the widest a picture is shown
MONO = "DejaVu Sans Mono"


def canvas(height):
    """One unit is a tenth of an inch, y runs from the top to the bottom."""
    fig = plt.figure(figsize=(WIDTH, height / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH * 10)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def box(ax, P, x, y, w, h, colour, fill=0.14, lw=1.6, dashed=False):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0",
        facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=lw,
        linestyle="--" if dashed else "-"))


def put(ax, x, y, text, colour, size=11, bold=False, mono=False, ha="center"):
    extra = {"family": MONO} if mono else {}
    ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va="center",
            fontweight="bold" if bold else "normal", linespacing=1.35, **extra)


def arrow(ax, a, b, colour, lw=2.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=15,
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0))


def draw_two_formats(P):
    fig, ax = canvas(36)
    # pickle: a row of instructions, one of them calls a function
    put(ax, 1, 2, "Pickle: a list of instructions", P.text, 12.5, True, ha="left")
    steps = [("fetch a\nfunction", P.bad), ("take this\ntext", P.dim), ("call it", P.bad), ("take these\nnumbers", P.dim)]
    for i, (label, colour) in enumerate(steps):
        x = 1 + i * 12.1
        box(ax, P, x, 4.6, 10, 7.4, colour, 0.16 if colour == P.bad else 0.07)
        put(ax, x + 5, 8.3, label, P.text, 10.5)
        if i < 3:
            arrow(ax, (x + 10.2, 8.3), (x + 12.0, 8.3), P.faint, 1.4)
    put(ax, 57.4, 8.3, "loading\nruns code", P.bad, 12, True)
    # safetensors: three blocks
    put(ax, 1, 19, "safetensors: a table and its numbers", P.text, 12.5, True, ha="left")
    parts = [(1, 9.5, "8 bytes", "length", P.c1), (11.3, 24, "64 bytes", "name, type, shape,\nposition as JSON", P.c2),
             (36.1, 11.3, "12 bytes", "three\nnumbers", P.c4)]
    for x, w, size, label, colour in parts:
        box(ax, P, x, 21.6, w, 11, colour, 0.18)
        put(ax, x + w / 2, 24.3, size, P.text, 11, True)
        put(ax, x + w / 2, 28.8, label, P.dim, 10.5)
    put(ax, 57.4, 27, "loading\nreads data", P.good, 12, True)
    save(fig, "mt_two_formats", P)


def draw_pinned_revision(P):
    fig, ax = canvas(31)
    xs = [9, 25, 41, 57]
    ax.plot([xs[0], xs[-1]], [15, 15], color=P.line_strong, linewidth=2.4, zorder=1)
    labels = [("March", "you test it"), ("April", "small fix"), ("May", "account stolen"), ("June", "you deploy")]
    for i, (x, (month, what)) in enumerate(zip(xs, labels)):
        colour = P.bad if i >= 2 else P.good
        ax.scatter([x], [15], s=230, color=P.soft(colour, 0.35), edgecolor=colour, linewidth=2, zorder=3)
        put(ax, x, 19.2, month, P.text, 11.5, True)
        put(ax, x, 21.6, what, P.dim, 10.5)
    # pinned: from June back to March; main: from June to the newest commit
    box(ax, P, 0.5, 2, 17, 5.4, P.good, 0.16)
    put(ax, 9, 4.7, "revision = 3f9c...", P.text, 10, mono=True)
    arrow(ax, (9, 7.8), (9, 12.4), P.good)
    box(ax, P, 48.5, 2, 17, 5.4, P.bad, 0.16)
    put(ax, 57, 4.7, "revision = main", P.text, 10, mono=True)
    arrow(ax, (57, 7.8), (57, 12.4), P.bad)
    put(ax, 9, 27, "always the file\nyou tested", P.good, 11, True)
    put(ax, 57, 27, "whatever is\nnewest", P.bad, 11, True)
    save(fig, "mt_pinned_revision", P)


for P in each_look():
    draw_two_formats(P)
    draw_pinned_revision(P)
print("4 pictures written")
