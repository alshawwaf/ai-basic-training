"""
Generate the pictures of the AI Factories lectures (Stage 5), each one twice:
"x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_ai_factories.py

Every figure in a picture comes from the lecture that shows it.

Pictures by lesson (all named af_*.png):
  5.1 The Token Machine:         answer odds, stored and used knobs, slices and blocks,
                                 the card beside the server
  5.2 Inside the AI Factory:     floors with owners and costs, request time, rack memory,
                                 token prices
  5.3 Protecting the AI Factory: three places for a firewall, acceleration, handoff file,
                                 policy phases

Colours and saving come from _look.py. Each draw_* function draws one picture in one look.
"""
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from _look import OUT, each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown
MONO = "DejaVu Sans Mono"


# ============================================================
# Helpers
# ============================================================

def canvas(height):
    """An empty drawing area for a diagram.

    One unit is a tenth of an inch: x runs from 0 to 66, y from 0 at the TOP
    to `height` at the bottom.
    """
    fig = plt.figure(figsize=(WIDTH, height / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH * 10)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def ink(P, colour):
    """The readable text colour that belongs to a series colour."""
    return {P.c1: P.s1, P.c2: P.info, P.c3: P.s4, P.c4: P.warn}.get(colour, colour)


def box(ax, P, x, y, w, h, colour, fill=0.14, lw=1.6, dashed=False, r=1.0):
    """A rounded box with a soft fill and a border in the same colour."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=lw,
        linestyle="--" if dashed else "-"))


def tile(ax, x, y, w, h, colour, **kwargs):
    """A plain filled rectangle without a border."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=colour, linewidth=0, **kwargs))


def put(ax, x, y, text, colour, size=10.5, bold=False, mono=False, ha="center", va="center"):
    extra = {"family": MONO} if mono else {}
    return ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va=va,
                   fontweight="bold" if bold else "normal", linespacing=1.3, **extra)


def arrow(ax, colour, start, end, lw=1.8, head=13, both=False):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=head, color=colour, linewidth=lw,
                                 shrinkA=0, shrinkB=0, joinstyle="miter"))


def line(ax, colour, *points, lw=1.8, ls="-"):
    ax.plot([p[0] for p in points], [p[1] for p in points], color=colour, lw=lw, ls=ls,
            solid_capstyle="round", solid_joinstyle="round")


def path(ax, colour, *points, lw=2.6, head=1.9):
    """A line with corners that ends in an arrow head (its last piece is level or upright)."""
    (xa, ya), (xb, yb) = points[-2:]
    length = abs(xb - xa) + abs(yb - ya)
    dx, dy = (xb - xa) / length, (yb - ya) / length
    neck = (xb - dx * head, yb - dy * head)
    line(ax, colour, *points[:-1], (neck[0] + dx * 0.3, neck[1] + dy * 0.3), lw=lw)
    half = head * 0.42
    ax.add_patch(Polygon([(xb, yb), (neck[0] - dy * half, neck[1] + dx * half),
                          (neck[0] + dy * half, neck[1] - dx * half)],
                         facecolor=colour, linewidth=0, zorder=5))


def badge(ax, P, x, y, text, colour):
    """A number in a small disc, to name a path."""
    ax.add_patch(Circle((x, y), 1.35, facecolor=P.card, edgecolor=colour, linewidth=1.8, zorder=6))
    ax.text(x, y + 0.05, text, color=ink(P, colour), fontsize=10.5, fontweight="bold",
            ha="center", va="center", zorder=7)


# ============================================================
# 5.1: The Token Machine
# ============================================================

def draw_answer_odds(P):
    """The chance that five draws in a row all land on the top word."""
    picks = [("sat", 0.63), ("on", 0.55), ("the", 0.55), ("mat", 0.53), ("stop", 0.53)]
    fig, ax = canvas(31.5)
    base, full = 24.5, 21.0
    step, w = 11.2, 8.2
    line(ax, P.line_strong, (0.5, base), (65.5, base), lw=1.2)
    tile(ax, 0.5, base - full, w, full, P.soft(P.dim, 0.30))
    put(ax, 0.5 + w / 2, base - full - 1.7, "100%", P.dim, 12, bold=True)
    put(ax, 0.5 + w / 2, base + 2.1, "the cat", P.dim, 11.5, mono=True)
    put(ax, 0.5 + w / 2, base + 5.2, "prompt", P.dim, 10.5)
    chance = 1.0
    for i, (word, p) in enumerate(picks):
        chance *= p
        x = 0.5 + (i + 1) * step + (65 - 5 * step - w) * (i + 1) / 5
        tile(ax, x, base - full * chance, w, full * chance, P.c1)
        put(ax, x + w / 2, base - full * chance - 1.7, f"{chance:.0%}", P.s1, 12, bold=True)
        put(ax, x + w / 2, base + 2.1, word, P.text, 11.5, bold=True, mono=True)
        put(ax, x + w / 2, base + 5.2, f"× {p:.2f}", P.dim, 10.5)
    save(fig, "af_answer_odds", P)


def draw_stored_used(P):
    """One tile is a billion knobs: what is stored and what one token uses."""
    fig, ax = canvas(32)
    rows, size, gap = 16, 1.17, 0.22
    top = 6.6

    def field(x, count, used):
        for i in range(count):
            col, row = divmod(i, rows)
            tile(ax, x + col * size, top + row * size, size - gap, size - gap,
                 P.c1 if i in used else P.soft(P.c1, 0.24))

    x1, x2 = 0.5, 16.4
    field(x1, 175, set(range(175)))
    # which tiles light up is drawn by chance, the number of them is not
    field(x2, 671, set(random.Random(5).sample(range(671), 37)))
    put(ax, x1, 1.5, "GPT-3", P.text, 12, bold=True, ha="left")
    put(ax, x1, 4.2, "175 stored", P.dim, 11, ha="left")
    put(ax, x2, 1.5, "DeepSeek-V3", P.text, 12, bold=True, ha="left")
    put(ax, x2, 4.2, "671 stored", P.dim, 11, ha="left")
    low = top + rows * size + 1.9
    put(ax, x1, low, "175 used", P.s1, 12, bold=True, ha="left")
    put(ax, x2, low, "37 used", P.s1, 12, bold=True, ha="left")
    y = low + 3.7
    tile(ax, x1, y - 0.55, 1.1, 1.1, P.c1)
    put(ax, x1 + 2, y, "works on this token", P.text, 10.5, ha="left")
    tile(ax, 21.5, y - 0.55, 1.1, 1.1, P.soft(P.c1, 0.24))
    put(ax, 23.5, y, "only sits in memory", P.text, 10.5, ha="left")
    put(ax, 65.5, y, "1 tile = 1 billion knobs", P.dim, 10.5, ha="right")
    save(fig, "af_stored_used", P)


def draw_slices_blocks(P):
    """The same board, cut into slices inside a server and into blocks between servers."""
    fig, ax = canvas(46.4)

    def server(x, y, w, h, layers, name, colour):
        """One server: eight slices, and a line across them for every layer drawn."""
        box(ax, P, x, y, w, h, P.dim, 0.07, lw=1.3)
        put(ax, x + 1.2, y + 1.9, name, P.text, 10.5, bold=True, ha="left")
        inner, sw = x + 1.2, (w - 2.4) / 8
        y0, h0 = y + 3.7, h - 4.9
        for i in range(8):
            tile(ax, inner + i * sw + 0.15, y0, sw - 0.3, h0, P.soft(colour, 0.30))
        for i in range(layers):
            yy = y0 + h0 * (i + 0.5) / layers
            line(ax, colour, (inner + 0.5, yy), (inner + 8 * sw - 0.5, yy), lw=1.6)
            for k in range(8):
                ax.add_patch(Circle((inner + (k + 0.5) * sw, yy), 0.38, facecolor=colour,
                                    edgecolor=P.card, linewidth=0.8, zorder=4))

    put(ax, 0.5, 1.6, "Slices", P.s1, 13, bold=True, ha="left")
    put(ax, 0.5, 4.4, "every layer on all eight GPUs", P.dim, 10.5, ha="left")
    server(0.5, 6.6, 29, 32, 12, "One server, layers 1 to 96", P.c1)

    put(ax, 36.5, 1.6, "Blocks of layers", P.info, 13, bold=True, ha="left")
    put(ax, 36.5, 4.4, "half of the stack on each server", P.dim, 10.5, ha="left")
    server(36.5, 6.6, 29, 13.2, 6, "Server 1, layers 1 to 48", P.dim)
    server(36.5, 25.4, 29, 13.2, 6, "Server 2, layers 49 to 96", P.dim)
    path(ax, P.c2, (40.5, 20.3), (40.5, 25), lw=4, head=2.4)
    put(ax, 43.2, 22.6, "the network", P.info, 11, bold=True, ha="left")

    put(ax, 0.5, 41.6, "Exchange at every layer", P.s1, 11, bold=True, ha="left")
    put(ax, 0.5, 44.5, "over direct links between GPUs", P.text, 10.5, ha="left")
    put(ax, 36.5, 41.6, "Exchange once per pass", P.info, 11, bold=True, ha="left")
    put(ax, 36.5, 44.5, "over the wire between servers", P.text, 10.5, ha="left")
    save(fig, "af_slices_blocks", P)


def draw_card_beside_server(P):
    """The DPU is a second computer in the path; the SuperNICs go round it."""
    fig, ax = canvas(38.4)
    # the server
    box(ax, P, 20.5, 0.6, 45, 28.6, P.dim, 0.06, lw=1.4)
    put(ax, 64.2, 2.8, "one server", P.dim, 10.5, ha="right")
    # the card
    box(ax, P, 22, 5, 17.6, 14.2, P.c2, 0.16, lw=2.2)
    put(ax, 30.8, 7.1, "DPU", P.info, 12.5, bold=True)
    box(ax, P, 23.4, 9.2, 14.8, 3.6, P.good, 0.22, lw=1.6, r=0.7)
    put(ax, 30.8, 11, "Firewall", P.good, 11, bold=True)
    put(ax, 30.8, 16, "own processor,\nmemory and system", P.text, 10)
    # the host
    box(ax, P, 46, 5, 18.2, 14.2, P.dim, 0.14)
    put(ax, 55.1, 7.1, "Host", P.text, 12.5, bold=True)
    put(ax, 55.1, 13.4, "the server's own\noperating system\nand programs", P.text, 10)
    # outside world
    box(ax, P, 0.4, 5, 13.6, 14.2, P.dim, 0.10)
    put(ax, 7.2, 12.1, "Users\nApps\nStorage", P.text, 10.5)
    arrow(ax, P.c2, (14.3, 11), (21.7, 11), lw=2.6, head=15, both=True)
    arrow(ax, P.c2, (39.9, 11), (45.7, 11), lw=2.6, head=15, both=True)
    # GPUs with a SuperNIC each
    for i in range(8):
        x = 22 + i * 5.35
        box(ax, P, x, 22.6, 4.75, 4.4, P.c1, 0.30, lw=1.3, r=0.6)
        put(ax, x + 2.375, 24.8, "GPU", P.text, 10, bold=True)
        line(ax, P.c1, (x + 2.375, 27), (x + 2.375, 33), lw=1.8)
        tile(ax, x + 1.0, 28.2, 2.75, 2.0, P.c1, zorder=4)
    line(ax, P.dim, (55.1, 19.2), (55.1, 21), lw=1.4)
    line(ax, P.dim, (24.4, 21), (61.8, 21), lw=1.4)
    for i in range(8):
        x = 24.375 + i * 5.35
        line(ax, P.dim, (x, 21), (x, 22.6), lw=1.4)
    put(ax, 19.4, 29.2, "8 SuperNICs", P.s1, 11, bold=True, ha="right")
    box(ax, P, 20.5, 33, 45, 4.6, P.c1, 0.14, lw=1.6)
    put(ax, 43, 35.3, "GPUs in other servers", P.text, 10.5)
    put(ax, 19.4, 35.3, "not past the firewall", P.dim, 10.5, ha="right")
    save(fig, "af_card_beside_server", P)


# ============================================================
# 5.2: Inside the AI Factory
# ============================================================

def draw_floor_owners(P):
    """Ten floors: the share of the bill on the left, the owner on the right."""
    floors = [
        (10, "User", None, ""), (9, "Model", None, "no line in the estimate"),
        (8, "Software", None, "no line in the estimate"), (7, "Networking", 13, "13%"),
        (6, "Storage", 1.5, "1 to 1.5%"), (5, "Servers", 42, "42%"),
        (4, "Cooling", 4, "4%"), (3, "Building", None, ""),
        (2, "Delivery", 33, "close to a third"), (1, "Generation", None, "no line in the estimate"),
    ]
    owners = [(9, 8, "Model service\nteam", P.c1), (7, 5, "Infrastructure\nteam", P.c2),
              (4, 3, "Facility team", P.c4), (2, 1, "Energy side", P.c3)]
    colour_of = {n: c for hi, lo, _, c in owners for n in range(lo, hi + 1)}
    fig, ax = canvas(40.8)
    put(ax, 0.5, 1.5, "Floor", P.dim, 10.5, bold=True, ha="left")
    put(ax, 17.5, 1.5, "Share of the bill", P.dim, 10.5, bold=True, ha="left")
    put(ax, 51.3, 1.5, "Who runs it", P.dim, 10.5, bold=True, ha="left")
    top, h = 3.4, 3.7
    for i, (n, name, share, label) in enumerate(floors):
        y = top + i * h
        colour = colour_of.get(n, P.dim)
        tile(ax, 0.5, y, 48.6, h - 0.35, P.soft(colour, 0.13))
        tile(ax, 0.5, y, 0.7, h - 0.35, colour)
        mid = y + (h - 0.35) / 2
        put(ax, 3.9, mid, str(n), ink(P, colour), 11, bold=True, ha="right")
        put(ax, 5, mid, name, P.text, 11, ha="left")
        x = 17.5
        if share:
            w = share * 0.44
            tile(ax, x, y + 0.65, w, h - 1.65, colour)
            x += w + 0.9
        put(ax, x, mid, label, P.text if share else P.dim, 10.5, bold=bool(share), ha="left")
    for hi, lo, who, colour in owners:
        y0, y1 = top + (10 - hi) * h + 0.3, top + (11 - lo) * h - 0.65
        line(ax, colour, (49.7, y0), (50.4, y0), (50.4, y1), (49.7, y1), lw=2)
        put(ax, 51.3, (y0 + y1) / 2, who, ink(P, colour), 11, bold=True, ha="left")
    save(fig, "af_floor_owners", P)


def draw_request_time(P):
    """Travel, the wait for the first token and the writing on one time axis."""
    fig, ax = canvas(31)
    x0, second = 1.0, 19.0

    def at(t):
        return x0 + t * second

    line(ax, P.line_strong, (at(0), 26.6), (65.5, 26.6), lw=1.2)
    for t in range(4):
        line(ax, P.line_strong, (at(t), 26.6), (at(t), 27.5), lw=1.2)
        put(ax, at(t), 29.2, f"{t} s", P.dim, 10.5)
    # travel: 21 milliseconds at the most
    tile(ax, at(0), 4.2, 0.021 * second, 3.4, P.c2)
    put(ax, at(0) + 1.4, 2.4, "Travel, 1,000 km and back", P.info, 11, bold=True, ha="left")
    put(ax, at(0) + 1.4, 5.9, "10 to 21 milliseconds: the thin line at the left", P.text, 10.5,
        ha="left")
    # the wait: 1 to 2.3 seconds
    put(ax, at(0) + 1.4, 10.6, "Until the first token", P.s1, 11, bold=True, ha="left")
    tile(ax, at(0), 12.4, 2.3 * second, 3.8, P.soft(P.c1, 0.32))
    tile(ax, at(0), 12.4, 1.0 * second, 3.8, P.soft(P.c1, 0.62))
    put(ax, at(0.5), 14.3, "about 1 second", P.text, 10.5, bold=True)
    put(ax, at(1.65), 14.3, "up to about 2.3 seconds", P.text, 10.5, bold=True)
    # the writing: 60 tokens in the second after 2.3 s
    put(ax, at(3.3), 18.8, "Then 60 tokens a second or more", ink(P, P.c4), 11, bold=True,
        ha="right")
    for i in range(60):
        tile(ax, at(2.3 + i / 60), 20.6, 0.17, 3.8, P.c4)
    save(fig, "af_request_time", P)


def draw_rack_seats(P):
    """The memory of one rack, to scale: the weights once, then about 300 conversations."""
    fig, ax = canvas(35.6)
    rows, cols, s = 10, 30, 2.076
    top = 7.2
    weights = 812 / 66 / rows * s
    tile(ax, 0.5, top, weights, rows * s - 0.28, P.c2)
    x1 = 0.5 + weights + 0.45
    for c in range(cols):
        for r in range(rows):
            seat = c == cols - 1 and r == rows - 1
            tile(ax, x1 + c * s, top + r * s, s - 0.28, s - 0.28,
                 P.c1 if seat else P.soft(P.c1, 0.30))
    put(ax, 0.5, 1.6, "Weights, 812 GB", P.info, 11.5, bold=True, ha="left")
    put(ax, 0.5, 4.3, "once, for everybody", P.dim, 10.5, ha="left")
    line(ax, P.c2, (1.6, 5.5), (1.6, 6.8), lw=1.6)
    put(ax, 65.5, 1.6, "About 300 conversations", P.s1, 11.5, bold=True, ha="right")
    put(ax, 65.5, 4.3, "each with its own KV cache", P.dim, 10.5, ha="right")
    low = top + rows * s
    xs = x1 + (cols - 1) * s + (s - 0.28) / 2
    line(ax, P.c1, (xs, low + 0.1), (xs, low + 1.6), lw=1.6)
    put(ax, 65.5, low + 3.1, "One square: 128,000 tokens, 66 GB", P.s1, 11, bold=True, ha="right")
    put(ax, 65.5, low + 6.2, "whole field: 20.7 terabytes of GPU memory in one rack", P.dim, 10.5,
        ha="right")
    save(fig, "af_rack_seats", P)


def draw_token_prices(P):
    """One tile is 20 cents: the price of a million tokens of each kind."""
    kinds = [("Cache read", 1, r"\$0.20", P.good, 0.5), ("Input", 20, r"\$4", P.c2, 14.6),
             ("Cache write", 25, r"\$5", P.c4, 24.6), ("Output, thinking", 100, r"\$20", P.c1, 41.6)]
    fig, ax = canvas(31.8)
    s, base = 2.38, 25.2
    for name, count, price, colour, x in kinds:
        for i in range(count):
            col, row = divmod(i, 10)
            tile(ax, x + col * s, base - (row + 1) * s, s - 0.3, s - 0.3, colour)
        put(ax, x, base + 2, price, ink(P, colour), 13, bold=True, ha="left")
        put(ax, x, base + 5, name, P.text, 10.5, ha="left")
    put(ax, 0.5, 1.4, "1 tile = \\$0.20\nper million\ntokens", P.dim, 10.5, ha="left", va="top")
    save(fig, "af_token_prices", P)


# ============================================================
# 5.3: Protecting the AI Factory
# ============================================================

def draw_three_places(P):
    """Perimeter, agent and card, and which of three paths each one sees."""
    fig, ax = canvas(46.6)
    front, east, fabric = P.c2, P.c4, P.c1
    # the data center network
    box(ax, P, 18.5, 10.6, 47, 4.4, P.dim, 0.12, lw=1.3)
    put(ax, 64.3, 12.8, "data center network", P.dim, 10.5, ha="right")
    # clients and perimeter
    box(ax, P, 0.4, 0.6, 12.4, 5.4, P.dim, 0.10, lw=1.3)
    put(ax, 6.6, 3.3, "Clients", P.text, 11)
    box(ax, P, 18.5, 0.6, 20, 5.4, P.good, 0.16, lw=2)
    put(ax, 28.5, 3.3, "Perimeter firewall", P.good, 10.5, bold=True)
    put(ax, 40, 3.3, "sees 1", P.text, 11, bold=True, ha="left")
    # two servers
    for x, name in [(18.5, "Server A"), (43.7, "Server B")]:
        box(ax, P, x, 19, 21.8, 18.4, P.dim, 0.06, lw=1.4)
        box(ax, P, x + 1.2, 20.2, 19.4, 4.6, P.good, 0.16, lw=2)
        put(ax, x + 10.9, 22.5, "Firewall on the card", P.good, 10, bold=True)
        put(ax, x + 1.6, 27, name, P.text, 11, bold=True, ha="left")
        box(ax, P, x + 1.2, 28.8, 9.2, 6.6, P.dim, 0.10, lw=1.4, dashed=True)
        put(ax, x + 5.8, 32.1, "agent on\nthe host", P.dim, 10)
        box(ax, P, x + 11.6, 28.8, 9, 6.6, P.c1, 0.22, lw=1.4)
        put(ax, x + 16.1, 32.1, "GPUs", P.text, 11, bold=True)
    put(ax, 17.2, 22.5, "sees 1 and 2", P.text, 11, bold=True, ha="right")
    put(ax, 17.2, 32.1, "sees only its\nown machine", P.dim, 10.5, ha="right")
    # GPU fabric
    box(ax, P, 18.5, 41.4, 47, 4.6, P.c1, 0.14, lw=1.6)
    put(ax, 42.1, 43.7, "GPU fabric", P.text, 10.5)
    put(ax, 17.2, 43.7, "3: past both\nfirewalls", P.text, 11, bold=True, ha="right")
    # path 1: clients, perimeter, network, card of server A
    path(ax, front, (13.3, 3.3), (18.2, 3.3))
    path(ax, front, (22.5, 6.3), (22.5, 19.9))
    badge(ax, P, 22.5, 8.3, "1", front)
    # path 2: card of server A, network, card of server B
    path(ax, east, (35.5, 19.9), (35.5, 12.8), (47.5, 12.8), (47.5, 19.9))
    badge(ax, P, 41.5, 12.8, "2", east)
    # path 3: GPUs of server A, fabric, GPUs of server B
    line(ax, fabric, (34.6, 35.6), (34.6, 43.7), (37.6, 43.7), lw=2.6)
    path(ax, fabric, (46.6, 43.7), (59.8, 43.7), (59.8, 35.7))
    badge(ax, P, 34.6, 39.4, "3", fabric)
    save(fig, "af_three_places", P)


def draw_acceleration(P):
    """Three connections: all in software, handed to the card, past the firewall."""
    fig, ax = canvas(36)
    xg, x0, x1 = 19.6, 22.6, 65.5
    rows = [(5.6, "Chat answer", "a few kilobytes"), (15.4, "Model pull", "812 GB"),
            (26.8, "Bypassed flow", "any size")]
    for y, name, size in rows:
        put(ax, 0.5, y + 1.1, name, P.text, 11.5, bold=True, ha="left")
        put(ax, 0.5, y + 4, size, P.dim, 10.5, ha="left")
    # the policy decides at the start of the first two
    box(ax, P, xg - 1.1, 4.2, 2.2, 18.2, P.good, 0.30, lw=1.8, r=0.8)
    put(ax, xg - 1.1, 1.8, "policy decides", P.good, 11, bold=True, ha="left")
    h = 5.2
    tile(ax, x0, 5.6, 5, h, P.c1)
    put(ax, x0 + 6.1, 8.2, "firewall software, to the end", P.s1, 10.5, bold=True, ha="left")
    tile(ax, x0, 15.4, 10.6, h, P.c1)
    tile(ax, x0 + 10.9, 15.4, x1 - x0 - 10.9, h, P.soft(P.c2, 0.42))
    put(ax, x0 + 10.9 + (x1 - x0 - 10.9) / 2, 18, "card hardware forwards the rest", P.text, 10.5,
        bold=True)
    put(ax, x0, 22.3, "first 10 MB in software", P.s1, 10.5, bold=True, ha="left")
    # past the firewall: no decision, no log
    ax.add_patch(Rectangle((xg - 1.1, 26.8), x1 - xg + 1.1, h, facecolor=P.soft(P.dim, 0.08),
                           edgecolor=P.dim, linewidth=1.4, linestyle=(0, (4, 3))))
    put(ax, (xg - 1.1 + x1) / 2, 29.4, "no decision, no inspection, no line in the log", P.text, 10.5)
    line(ax, P.line_strong, (0.5, 24.8), (65.5, 24.8), lw=1)
    put(ax, x1, 34.6, "lengths are not to scale", P.dim, 10, ha="right")
    save(fig, "af_acceleration", P)


def draw_handoff_file(P):
    """From two scripts to one file to 200 cards: who does what, and how often."""
    fig, ax = canvas(44.2)
    put(ax, 0.5, 1.6, "Provider", P.info, 12.5, bold=True, ha="left")
    box(ax, P, 0.4, 3.6, 27, 7.4, P.c2, 0.14)
    put(ax, 13.9, 6, "config_MDS.py", P.text, 11, bold=True, mono=True)
    put(ax, 13.9, 8.9, "once per management server", P.dim, 10.5)
    arrow(ax, P.dim, (13.9, 11.3), (13.9, 14.3))
    box(ax, P, 0.4, 14.6, 27, 7.4, P.c2, 0.14)
    put(ax, 13.9, 17, "createDomain.py", P.text, 11, bold=True, mono=True)
    put(ax, 13.9, 19.9, "once per tenant", P.dim, 10.5)
    # what the second script makes
    arrow(ax, P.dim, (27.7, 16.6), (37.3, 9.2))
    box(ax, P, 37.6, 0.6, 28, 11.6, P.dim, 0.10)
    put(ax, 51.6, 2.9, "Domain of the tenant", P.text, 11, bold=True)
    put(ax, 51.6, 7.9, "administrator\nGPC object\nfirst policy", P.text, 10.5)
    arrow(ax, P.c4, (27.7, 18.3), (37.3, 18.3), lw=2.6, head=16)
    box(ax, P, 37.6, 14.6, 28, 7.4, P.c4, 0.24, lw=2.4)
    put(ax, 51.6, 17, "Handoff file", P.warn, 12, bold=True)
    put(ax, 51.6, 19.9, "one, with the API key in it", P.text, 10.5)
    line(ax, P.line_strong, (0.5, 25), (65.5, 25), lw=1.1, ls=(0, (4, 3)))
    # the tenant
    put(ax, 0.5, 27.6, "Tenant", P.s1, 12.5, bold=True, ha="left")
    arrow(ax, P.c4, (51.6, 22.3), (51.6, 29.3), lw=2.6, head=16)
    put(ax, 0.5, 31.6, "200 cards, one copy on each", P.text, 11, bold=True, ha="left")
    put(ax, 0.5, 34.9, "./AIFFctl install", P.text, 10.5, mono=True, ha="left")
    put(ax, 0.5, 37.8, "once per card", P.dim, 10.5, ha="left")
    s = 1.4
    for c in range(20):
        for r in range(10):
            x, y = 37.6 + c * s, 29.8 + r * s
            tile(ax, x, y, s - 0.25, s - 0.25, P.soft(P.c1, 0.42))
            tile(ax, x + 0.37, y + 0.37, 0.42, 0.42, P.c4)
    save(fig, "af_handoff_file", P)


def draw_policy_phases(P):
    """Three states of one rule base: record, name, close."""
    fig, ax = canvas(36.6)
    named = [("prefill to decode", "accept", P.good), ("nodes to storage", "accept", P.good)]
    clean = ("cleanup", "drop, log", P.dim)
    phases = [
        ("1. Record", "two to four weeks", [("all server to server", "accept, log", P.c4), clean], 1.0),
        ("2. Name", "rules from the log", named + [("all server to server", "accept, log", P.c4), clean], 0.4),
        ("3. Close", "date set on day one", named + [("all server to server", "drop", P.bad), clean], 0.05),
    ]
    w, gap = 20.4, 2.1
    for i, (title, when, rules, share) in enumerate(phases):
        x = 0.4 + i * (w + gap)
        put(ax, x, 1.6, title, P.text, 12.5, bold=True, ha="left")
        put(ax, x, 4.4, when, P.dim, 10.5, ha="left")
        # the cleanup rule stays at the bottom, the wide rule right above it
        for k, (what, action, colour) in enumerate(reversed(rules)):
            y = 24 - k * 5.8
            wide = what == "all server to server"
            box(ax, P, x, y, w, 5.2, colour, 0.26 if wide else 0.10, lw=2.2 if wide else 1.2, r=0.7)
            put(ax, x + 1, y + 1.65, what, P.text, 10, bold=wide, ha="left")
            put(ax, x + 1, y + 3.75, action, ink(P, colour), 10, bold=True, ha="left")
        # how much still matches the wide rule (a drawing)
        tile(ax, x, 34.4, w, 1.5, P.soft(P.c4, 0.20))
        tile(ax, x, 34.4, w * share, 1.5, P.c4)
    put(ax, 0.4, 32.2, "Traffic that only the wide rule matches", P.warn, 10.5, bold=True, ha="left")
    save(fig, "af_policy_phases", P)


PICTURES = [
    draw_answer_odds, draw_stored_used, draw_slices_blocks, draw_card_beside_server,
    draw_floor_owners, draw_request_time, draw_rack_seats, draw_token_prices,
    draw_three_places, draw_acceleration, draw_handoff_file, draw_policy_phases,
]

if __name__ == "__main__":
    for P in each_look():
        for draw in PICTURES:
            draw(P)
        print(f"  {P.look} look: {len(PICTURES)} pictures")
    print(f"\n{len(PICTURES)} AI factory pictures, each in two looks, written to {OUT}")
