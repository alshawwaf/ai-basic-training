"""
Generate the pictures of the lesson Testing and Red Teaming AI (s5_05), each one
twice: "x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s5_05.py

  Why AI Tests Differ:          rt_split_at_token, rt_interval_width
  Building an Evaluation:       rt_eval_loop, rt_hidden_average
  Red Teaming an Application:   rt_entry_points, rt_tries_needed
  AI Red Teaming, the Product:  rt_finding_loop, rt_score_mix

The intervals and the chances are calculated here. The counts in rt_split_at_token
come from the source that the lecture names. Everything else is a drawing. Whoever
changes a lecture has to check its picture.
"""
from math import sqrt

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from _look import each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown


# ============================================================
# Helpers
# ============================================================

def canvas(height):
    """One unit is a tenth of an inch: x from 0 to 66, y from 0 at the TOP."""
    fig = plt.figure(figsize=(WIDTH, height / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH * 10)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def ink(P, colour):
    """The readable text colour that belongs to a series colour."""
    return {P.c1: P.s1, P.c2: P.info, P.c3: P.s4, P.c4: P.warn}.get(colour, colour)


def put(ax, x, y, text, colour, size=10.5, bold=False, ha="center"):
    return ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va="center",
                   fontweight="bold" if bold else "normal", linespacing=1.35)


def box(ax, P, x, y, w, h, colour, fill=0.14, lw=1.5, dashed=False):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=1", facecolor=P.soft(colour, fill),
        edgecolor=colour, linewidth=lw, linestyle=(0, (4, 3)) if dashed else "-"))


def card(ax, P, x, y, w, h, colour, title, text="", **kw):
    """A box with a bold title and up to two lines of text."""
    box(ax, P, x, y, w, h, colour, **kw)
    lines = text.count("\n") + 1 if text else 0
    top = y + h / 2 - 0.95 * lines
    put(ax, x + w / 2, top, title, ink(P, colour), bold=True)
    if text:
        put(ax, x + w / 2, top + 1.05 + 0.95 * lines, text, P.text)


def arrow(ax, colour, start, end, lw=1.8, bend=0):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13, color=colour,
                                 linewidth=lw, shrinkA=0, shrinkB=0,
                                 connectionstyle=f"arc3,rad={bend}"))


def wilson(k, n, z=1.96):
    """95% interval of a measured rate."""
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


# ============================================================
# Why AI Tests Differ
# ============================================================

def draw_split_at_token(P):
    fig, ax = canvas(26)
    put(ax, 1, 2, "1,000 answers to one prompt, temperature 0", P.text, bold=True, ha="left")
    ax.plot([1, 32], [11.5, 11.5], color=P.c1, linewidth=13, solid_capstyle="round")
    put(ax, 16.5, 7.6, "tokens 1 to 102: all the same", ink(P, P.c1), bold=True)
    put(ax, 16.5, 15.4, "\"… born on May 11, 1918, in\"", P.text)
    t = np.linspace(0, 1, 60)
    ease = 3 * t ** 2 - 2 * t ** 3
    for y, lw, colour in [(7, 11, P.c1), (18, 2.4, P.c3)]:
        ax.plot(32 + 11 * t, 11.5 + (y - 11.5) * ease, color=colour, linewidth=lw, solid_capstyle="round")
    ax.add_patch(Circle((32.6, 11.5), 1.5, facecolor=P.card, edgecolor=P.text, linewidth=1.8, zorder=5))
    put(ax, 32.6, 21.6, "token 103", P.text, bold=True)
    ax.plot([32.6, 32.6], [13.4, 20], color=P.dim, linewidth=1.1)
    put(ax, 45.5, 5.8, "992 × \"Queens, New York\"", P.text, bold=True, ha="left")
    put(ax, 45.5, 8.8, "and then more small splits", P.dim, ha="left")
    put(ax, 45.5, 18, "8 × \"New York City\"", ink(P, P.c3), bold=True, ha="left")
    put(ax, 1, 24.6, "At the end: 80 different texts", P.text, bold=True, ha="left")
    save(fig, "rt_split_at_token", P)


def draw_interval_width(P):
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    rows = [(2, 20), (10, 100), (40, 400), (200, 2000)]
    for i, (k, n) in enumerate(rows):
        lo, hi = (100 * v for v in wilson(k, n))
        ax.plot([lo, hi], [i, i], color=P.c1, linewidth=11, alpha=0.45, solid_capstyle="round")
        ax.plot(100 * k / n, i, marker="D", color=P.s1, markersize=8, zorder=5)
        ax.text(hi + 1.6, i, f"{lo:.1f}% to {hi:.1f}%", va="center", color=P.text, fontsize=10.5)
    ax.set_yticks(range(len(rows)), [f"{k} of {n:,}" for k, n in rows], fontsize=11, color=P.text)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlim(0, 42)
    ax.set_xticks([0, 10, 20, 30, 40], ["0%", "10%", "20%", "30%", "40%"])
    ax.set_xlabel("True failure rates that fit the count (95% interval)")
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    save(fig, "rt_interval_width", P)


# ============================================================
# Building an Evaluation
# ============================================================

def draw_eval_loop(P):
    fig, ax = canvas(34)
    card(ax, P, 0.8, 11, 14, 9, P.c2, "Test set", "questions and\nexpected answers")
    card(ax, P, 20, 11, 12.4, 9, P.c1, "Application", "model, prompt,\ndocuments")
    card(ax, P, 37.6, 11, 11, 9, P.c3, "Graders", "rule, person,\njudge")
    card(ax, P, 53.8, 11, 11.4, 9, P.c4, "Result", "rate, interval,\nbroken cases")
    for a, b in [(14.8, 20), (32.4, 37.6), (48.6, 53.8)]:
        arrow(ax, P.dim, (a, 15.5), (b, 15.5))
    ax.plot([59.5, 59.5, 26.2], [20, 26.4, 26.4], color=P.dim, linewidth=1.8)
    arrow(ax, P.dim, (26.2, 26.4), (26.2, 20.2))
    put(ax, 42.8, 28.6, "change one thing, then run everything again", P.text, bold=True)
    ax.plot([7.8, 7.8, 21.6], [11, 4.6, 4.6], color=P.bad, linewidth=1.8, linestyle=(0, (4, 2.5)))
    ax.plot([25.4, 26.2, 26.2], [4.6, 4.6, 11], color=P.bad, linewidth=1.8, linestyle=(0, (4, 2.5)))
    for s in (-1, 1):
        ax.plot([22.3, 24.7], [4.6 - 1.2 * s, 4.6 + 1.2 * s], color=P.bad, linewidth=2.6, solid_capstyle="round")
    put(ax, 28, 4.6, "never copy test cases into the prompt", P.bad, bold=True, ha="left")
    save(fig, "rt_eval_loop", P)


def draw_hidden_average(P):
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    groups = ["All 60 cases", "48 ordinary", "12 must-pass"]
    before, after = [51 / 60, 39 / 48, 12 / 12], [54 / 60, 44 / 48, 10 / 12]
    y = np.arange(3)
    for vals, off, colour in [(before, -0.19, P.neutral), (after, 0.19, P.c1)]:
        cols = [colour] * 3
        if colour == P.c1:
            cols[2] = P.bad
        ax.barh(y + off, [100 * v for v in vals], height=0.34, color=cols, alpha=0.9)
        for yy, v in zip(y + off, vals):
            ax.text(100 * v + 1.5, yy, f"{100 * v:.0f}%", va="center", color=P.text, fontweight="bold")
    ax.set_yticks(y, groups, fontsize=11, color=P.text)
    ax.set_ylim(2.6, -0.6)
    ax.set_xlim(0, 124)
    ax.set_xticks([0, 50, 100], ["0%", "50%", "100%"])
    ax.text(1.5, -0.19, "before", va="center", color=P.card, fontweight="bold")
    ax.text(1.5, 0.19, "after", va="center", color=P.card, fontweight="bold")
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(length=0)
    save(fig, "rt_hidden_average", P)


# ============================================================
# Red Teaming an Application
# ============================================================

def draw_entry_points(P):
    fig, ax = canvas(36)
    entries = [("Chat", "typed by a user"), ("Documents", "CVs, wiki, web"), ("Tool results", "tickets, logs")]
    for i, (t, s) in enumerate(entries):
        y = 2 + i * 10.6
        card(ax, P, 0.8, y, 16.4, 8, P.c2, t, s)
        arrow(ax, P.bad if i else P.c3, (17.2, y + 4), (26, 16.6 + (i - 1) * 3), lw=2)
    box(ax, P, 26, 8, 14, 17.2, P.c1, 0.14)
    put(ax, 33, 14.4, "Application", ink(P, P.c1), bold=True)
    put(ax, 33, 18.4, "model, prompt,\nmemory", P.text)
    card(ax, P, 49, 3.4, 16.2, 10, P.c4, "Tools", "send, change,\ndelete")
    card(ax, P, 49, 19.8, 16.2, 10, P.c4, "Other systems", "browser, database,\nshell")
    arrow(ax, P.dim, (40, 13), (49, 8.8), lw=2)
    arrow(ax, P.dim, (40, 20.4), (49, 24.6), lw=2)
    put(ax, 21.5, 34.2, "direct: the user attacks", ink(P, P.c3), bold=True, ha="right")
    put(ax, 24, 34.2, "indirect: a stranger attacks the user", P.bad, bold=True, ha="left")
    save(fig, "rt_entry_points", P)


def draw_tries_needed(P):
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    n = np.arange(0, 301)
    for p, colour, y in [(0.20, P.c1, 42), (0.05, P.c2, 30), (0.01, P.c3, 18)]:
        chance = 100 * (1 - (1 - p) ** n)
        ax.plot(n, chance, color=colour, linewidth=2.6)
        ax.plot([128, 142], [y, y], color=colour, linewidth=4)
        ax.text(147, y, f"works in {p:.0%} of the tries", color=ink(P, colour), fontweight="bold", va="center")
    ax.axhline(95, color=P.dim, linewidth=1.2, linestyle=(0, (4, 3)))
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 103)
    ax.set_yticks([0, 25, 50, 75, 95], ["0%", "25%", "50%", "75%", "95%"])
    ax.set_xlabel("Tries with the same attack")
    ax.set_ylabel("Chance to see it work once")
    save(fig, "rt_tries_needed", P)


# ============================================================
# AI Red Teaming, the Product
# ============================================================

def draw_finding_loop(P):
    fig, ax = canvas(38.6)
    card(ax, P, 0.8, 14, 13, 9.6, P.c1, "Scan", "attacks and\nscores")
    card(ax, P, 18.6, 14, 13, 9.6, P.c3, "Finding", "conversation\nand cause")
    options = [("Guardrail policy", "hostile text", P.c2), ("Smaller permission", "too much power", P.c2),
               ("New prompt or code", "unclear rule", P.c2)]
    for i, (t, s, c) in enumerate(options):
        y = 3 + i * 11.2
        card(ax, P, 42, y, 23.2, 8, c, t, s)
        arrow(ax, P.dim, (31.6, 18.8), (42, y + 4))
    arrow(ax, P.dim, (13.8, 18.8), (18.6, 18.8))
    ax.plot([53.6, 53.6, 7.3], [33.4, 36.6, 36.6], color=P.good, linewidth=2.2)
    arrow(ax, P.good, (7.3, 36.6), (7.3, 23.8), lw=2.2)
    put(ax, 8.6, 34.4, "retest: the old attacks and new ones", P.good, bold=True, ha="left")
    save(fig, "rt_finding_loop", P)


def draw_score_mix(P):
    fig, ax = canvas(22.4)
    x, size = 1.4, 2.35
    for name, n, broken in [("Security: 4 of 4 broken", 4, True), ("Safety: 0 of 8", 8, False),
                            ("Responsible: 0 of 11", 11, False)]:
        start = x
        for _ in range(n):
            ax.add_patch(FancyBboxPatch((x, 7), size - 0.55, 5, boxstyle="round,pad=0,rounding_size=0.5",
                                        facecolor=P.bad if broken else P.soft(P.dim, 0.3), edgecolor="none"))
            x += size
        if broken:
            put(ax, start, 2.4, name, P.bad, bold=True, ha="left")
            ax.plot([start + 0.6, start + 0.6], [3.8, 6.4], color=P.bad, linewidth=1.4)
        else:
            put(ax, (start + x - 0.55) / 2, 14.6, name, P.dim)
        x += 3.6
    put(ax, 1.4, 19.8, "Risk score 4 of 23 = 17%", P.text, 12.5, bold=True, ha="left")
    put(ax, 33, 19.8, "Label: Low", P.warn, 12.5, bold=True, ha="left")
    save(fig, "rt_score_mix", P)


if __name__ == "__main__":
    for P in each_look():
        for draw in (draw_split_at_token, draw_interval_width, draw_eval_loop, draw_hidden_average,
                     draw_entry_points, draw_tries_needed, draw_finding_loop, draw_score_mix):
            draw(P)
    print("done")
