"""
Generate the pictures of the lecture "The OWASP Ten" (lesson AI Guardrails), each
one twice: "x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s5_03_owasp.py

owasp_moves.png    the list of 2026 and how far each risk moved since the list before
owasp_places.png   where each risk strikes in an application (a drawing, our reading)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from _look import each_look, save

# name in 2026, place in the list before, place in 2026
RANKS = [
    ("Prompt Injection", 1, 1), ("Sensitive Information Disclosure", 2, 2),
    ("Excessive Agency", 6, 3), ("Supply Chain", 3, 4),
    ("Data and Model Poisoning", 4, 5), ("Unbounded Consumption", 10, 6),
    ("Misinformation", 9, 7), ("Hidden Context Exposure", 7, 8),
    ("Vector and Embedding Weaknesses", 8, 9), ("Improper Output Handling", 5, 10),
]
MOVED = {-3: "up three", -4: "up four", -2: "up two", 5: "down five"}


def canvas(height):
    """One unit is a tenth of an inch: x from 0 to 66, y from 0 at the top."""
    fig = plt.figure(figsize=(6.6, height / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 66)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def put(ax, x, y, text, colour, size=10.5, bold=False, ha="center"):
    ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va="center",
            fontweight="bold" if bold else "normal", linespacing=1.3, zorder=6)


def badge(ax, P, x, y, n, colour, r=1.75):
    ax.add_patch(Circle((x, y), r, facecolor=P.soft(colour, 0.26), edgecolor=colour,
                        linewidth=1.5, zorder=5))
    put(ax, x, y + 0.05, str(n), P.text, 10.5, bold=True)


def draw_moves(P):
    fig, ax = canvas(47.4)
    left, right = 2.6, 19
    put(ax, 0.8, 1.4, "Before", P.dim, 11, bold=True, ha="left")
    put(ax, right, 1.4, "2026", P.dim, 11, bold=True)
    for name, old, new in RANKS:
        steep = abs(new - old) >= 2
        colour = (P.c3 if new < old else P.c2) if steep else P.dim
        ink = (P.s4 if new < old else P.info) if steep else P.dim
        y0, y1 = 1.4 + old * 4.35, 1.4 + new * 4.35
        ax.plot([left, right - 1.8], [y0, y1], color=colour, linewidth=3 if steep else 1.2,
                solid_capstyle="round", zorder=3 if steep else 2)
        ax.add_patch(Circle((left, y0), 0.75, facecolor=colour, edgecolor="none", zorder=5))
        badge(ax, P, right, y1, new, colour)
        put(ax, right + 3.2, y1, name, P.text, 11, bold=steep, ha="left")
        put(ax, 65.2, y1, MOVED.get(new - old, "stayed" if new == old else "down one"),
            ink, 10.5, bold=steep, ha="right")
    save(fig, "owasp_moves", P)


def draw_places(P):
    fig, ax = canvas(31)
    stations = [(6.2, "Before\nthe start", [4, 5]), (20.5, "Question,\ndocuments", [1, 2, 8, 9]),
                (34, "Model", [6, 7]), (47.2, "Answer", [10]), (60, "Tools", [3])]
    main, part = {1}, {2, 3, 5, 8, 10}
    for i, (x, name, risks) in enumerate(stations):
        w = 11
        ax.add_patch(FancyBboxPatch((x - w / 2, 9.4), w, 7, boxstyle="round,pad=0,rounding_size=1",
                                    facecolor=P.soft(P.c1, 0.10), edgecolor=P.line_strong if i else P.dim,
                                    linewidth=1.3, linestyle="-" if i else (0, (4, 3))))
        put(ax, x, 12.9, name, P.text, 10.5, bold=True)
        if i:
            a = stations[i - 1][0] + w / 2
            ax.add_patch(FancyArrowPatch((a, 12.9), (x - w / 2, 12.9), arrowstyle="-|>", mutation_scale=11,
                                         color=P.dim, linewidth=1.4, shrinkA=0, shrinkB=0))
        for k, n in enumerate(risks):
            colour = P.good if n in main else P.warn if n in part else P.bad
            badge(ax, P, x + (k % 2 - (0.5 if len(risks) > 1 else 0)) * 4.4, 19.8 + (k // 2) * 4.2, n, colour)
    for x in (27.25, 53.6):
        ax.plot([x, x], [6.2, 17.4], color=P.good, linewidth=6, solid_capstyle="round", zorder=4)
        ax.plot([x, x], [3.6, 4.6], color=P.good, linewidth=1.2)
    ax.plot([27.25, 53.6], [3.6, 3.6], color=P.good, linewidth=1.2)
    put(ax, 40.4, 1.7, "the guardrail reads here", P.good, 11, bold=True)
    for x, colour, text in ((3, P.good, "its main job"), (22, P.warn, "it helps in part"),
                            (44.5, P.bad, "it does not touch it")):
        ax.add_patch(Circle((x, 29.2), 0.95, facecolor=P.soft(colour, 0.26), edgecolor=colour, linewidth=1.5))
        put(ax, x + 2, 29.2, text, P.dim, 10.5, ha="left")
    save(fig, "owasp_places", P)


if __name__ == "__main__":
    for look in each_look():
        draw_moves(look)
        draw_places(look)
