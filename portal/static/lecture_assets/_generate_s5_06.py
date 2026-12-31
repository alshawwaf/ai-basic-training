"""
Generate the pictures of the lesson Attackers and Defenders with AI, each one
twice: "x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s5_06.py

Measurements (copied by hand from the published source, see the lecture):
  ad_click_rates    Heiding and others, arXiv 2412.00586
  ad_recognition    Diel and others, Computers in Human Behavior Reports 16, 2024
  ad_triage_spread  Alert-Bench, arXiv 2612.08243, table of F1 scores, scenario 1
Drawings of what the lectures say, not measurements:
  ad_attack_path, ad_two_channels, ad_signoff
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from _look import each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown


# ============================================================
# Helpers
# ============================================================

def canvas(height):
    """An empty drawing area. One unit is a tenth of an inch: x runs from 0 to
    66, y from 0 at the TOP to `height` at the bottom."""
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


def card(ax, P, x, y, w, h, colour, title, text="", fill=0.14):
    """A box with a bold title and, below it, lines of text."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1",
                                facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=1.5))
    if not text:
        put(ax, x + w / 2, y + h / 2, title, ink(P, colour), bold=True)
        return
    lines = text.count("\n") + 1
    top = y + h / 2 - 0.95 * lines
    put(ax, x + w / 2, top, title, ink(P, colour), bold=True)
    put(ax, x + w / 2, top + 1.05 + 0.95 * lines, text, P.text)


def arrow(ax, colour, start, end, lw=1.8, bend=0.0):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                 connectionstyle=f"arc3,rad={bend}",
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0))


def person(ax, colour, x, y):
    """A head and shoulders, about 5 units high."""
    ax.add_patch(Circle((x, y - 1.5), 1.35, facecolor=colour, edgecolor="none"))
    ax.add_patch(FancyBboxPatch((x - 2.1, y + 0.6), 4.2, 1.9, facecolor=colour, edgecolor="none",
                                boxstyle="round,pad=0,rounding_size=0.95"))


# ============================================================
# Step 1: The Attacker's New Tools
# ============================================================

def draw_click_rates(P):
    names = ["Ordinary phishing", "Human experts", "AI alone", "AI with a human"]
    rates = [12, 54, 54, 56]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.5))
    colours = [P.soft(P.dim, 0.55), P.c2, P.c1, P.c1]
    ax.barh(names, rates, color=colours, height=0.62)
    for i, v in enumerate(rates):
        ax.text(v + 1.2, i, f"{v}%", va="center", color=P.text, fontsize=12.5, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 66)
    ax.set_xticks([])
    ax.grid(False)
    ax.tick_params(axis="y", length=0, labelsize=11.5, labelcolor=P.text)
    ax.spines["bottom"].set_visible(False)
    ax.set_title("People who clicked the link", loc="left")
    save(fig, "ad_click_rates", P)


def draw_attack_path(P):
    fig, ax = canvas(31.5)
    stages = [("Research", "reads public\nposts", "less on\npublic show"),
              ("Entry", "texts, voices,\nexploits", "passkeys,\nIPS, patches"),
              ("Movement", "tries many\npasswords", "segments,\nlogin alerts"),
              ("Collection", "sorts files\nby value", "rights,\nDLP"),
              ("Exit", "writes the\nupload tool", "outbound\nchecks")]
    put(ax, 0.8, 1.6, "What a model speeds up", ink(P, P.c1), 11.5, bold=True, ha="left")
    put(ax, 0.8, 29.9, "What still stops it", P.good, 11.5, bold=True, ha="left")
    w, gap = 11.4, 1.85
    for i, (name, fast, stop) in enumerate(stages):
        x = 0.8 + i * (w + gap)
        mid = x + w / 2
        put(ax, mid, 5.9, fast, P.text, 10)
        arrow(ax, P.c1, (mid, 8.4), (mid, 11.6))
        card(ax, P, x, 12, w, 5.4, P.c1, name, fill=0.2)
        if i:
            arrow(ax, P.dim, (x - gap + 0.1, 14.7), (x - 0.1, 14.7), lw=1.4)
        ax.plot([mid - 2.4, mid + 2.4], [20.4, 20.4], color=P.good, linewidth=5, solid_capstyle="round")
        put(ax, mid, 24.6, stop, P.text, 10)
    save(fig, "ad_attack_path", P)


# ============================================================
# Step 2: Verify, Do Not Recognise
# ============================================================

def draw_recognition(P):
    rows = [("Voices", 62.08, 38.23, 83.18), ("Video", 57.31, 47.80, 66.57),
            ("Pictures", 53.16, 42.12, 64.64), ("Text", 52.00, 37.42, 65.88)]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    for i, (_, mean, low, high) in enumerate(rows):
        ax.plot([low, high], [i, i], color=P.soft(P.c1, 0.5), linewidth=9, solid_capstyle="round")
        ax.plot(mean, i, "o", color=P.c1, markersize=11, markeredgecolor=P.card, markeredgewidth=1.6)
        ax.text(98, i, f"{mean:.0f}%", va="center", ha="right", color=P.text, fontsize=12.5, fontweight="bold")
    ax.axvline(50, color=P.bad, linewidth=1.8, linestyle=(0, (4, 3)), zorder=0)
    ax.text(51.2, -0.85, "guessing", color=P.bad, fontsize=10.5, fontweight="bold", ha="left")
    ax.set_yticks(range(4), [r[0] for r in rows])
    ax.tick_params(axis="y", length=0, labelsize=11.5, labelcolor=P.text)
    ax.set_ylim(3.6, -1.2)
    ax.set_xlim(20, 100)
    ax.set_xticks([25, 50, 75, 100], ["25%", "50%", "75%", "100%"])
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Right answers of people who had to tell a fake from real material")
    save(fig, "ad_recognition", P)


def draw_two_channels(P):
    fig, ax = canvas(35)
    for top, title, colour in [(0, "Ask on the channel of the caller", P.bad),
                               (18, "Ask on a channel that you choose", P.good)]:
        put(ax, 0.8, top + 1.6, title, colour, 11.5, bold=True, ha="left")
        person(ax, P.c2, 5.4, top + 8.2)
        put(ax, 5.4, top + 13, "You", P.text, bold=True)
    # above: request and question use the same line
    person(ax, P.bad, 60, 8.2)
    put(ax, 60, 13, "Thief", P.bad, bold=True)
    arrow(ax, P.dim, (55.4, 6.4), (10, 6.4))
    put(ax, 32.7, 4.6, "\"Pay today\"", P.text)
    arrow(ax, P.bad, (10, 9.8), (55.4, 9.8))
    put(ax, 32.7, 11.7, "\"Is this really you?\"  \"Of course.\"", P.text)
    # below: the number comes from the directory
    card(ax, P, 22, 23.1, 17, 6.8, P.c2, "Directory", "number on file")
    arrow(ax, P.good, (10, 26.5), (21.6, 26.5))
    arrow(ax, P.good, (39.4, 26.5), (55.4, 26.5))
    person(ax, P.good, 60, 26.2)
    put(ax, 60, 31, "Real director", P.good, bold=True)
    put(ax, 30.5, 32.8, "\"I never called you.\"", P.text)
    save(fig, "ad_two_channels", P)


# ============================================================
# Step 3: AI in the SOC
# ============================================================

def draw_triage_spread(P):
    models = ["GPT-4.1", "GPT-5.4", "Haiku 5.5"]
    scores = [[.744, .625, .622, .550, .371], [.684, .763, .718, .770, .560], [.953, .877, .930, .414, .547]]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
    for i, row in enumerate(scores):
        ax.plot([min(row), max(row)], [i, i], color=P.soft(P.series[i], 0.4), linewidth=8, solid_capstyle="round")
        ax.plot(row, [i] * 5, "o", color=P.series[i], markersize=11, markeredgecolor=P.card, markeredgewidth=1.6)
        ax.text(min(row) - 0.025, i, f"{min(row):.2f}", va="center", ha="right", color=P.dim, fontsize=10.5)
        ax.text(max(row) + 0.025, i, f"{max(row):.2f}", va="center", ha="left", color=P.text, fontsize=10.5, fontweight="bold")
    ax.set_yticks(range(3), models)
    ax.tick_params(axis="y", length=0, labelsize=11.5, labelcolor=P.text)
    ax.set_ylim(2.6, -0.6)
    ax.set_xlim(0.25, 1.05)
    ax.set_xticks([0.4, 0.6, 0.8, 1.0])
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("F1 score, five set-ups for each model (1.0 is perfect)")
    save(fig, "ad_triage_spread", P)


def draw_signoff(P):
    fig, ax = canvas(35)
    card(ax, P, 0.8, 12.6, 16, 9.6, P.c2, "Alert", "from classifiers\nand anomaly scores")
    card(ax, P, 21.4, 12.6, 16, 9.6, P.c1, "Assistant", "collects evidence,\nsuggests a verdict")
    arrow(ax, P.dim, (17.1, 17.4), (21.1, 17.4))
    lanes = [(1, P.good, "It acts, then reports", "cheap and easy to undo:\nblock one domain"),
             (12.6, P.warn, "A person approves", "costly, can be undone:\nlock an account"),
             (24.2, P.bad, "A person decides", "stops the business:\na domain controller")]
    for y, colour, title, text in lanes:
        card(ax, P, 43, y, 22.2, 9.6, colour, title, text)
        arrow(ax, colour, (37.7, 17.4), (42.7, y + 4.8))
    save(fig, "ad_signoff", P)


if __name__ == "__main__":
    for palette in each_look():
        for draw in (draw_click_rates, draw_attack_path, draw_recognition,
                     draw_two_channels, draw_triage_spread, draw_signoff):
            draw(palette)
    print("6 pictures written, each in two looks")
