"""
Generate the pictures of the lesson Tool Calling and Agents (s4_05), each one twice:
"x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s4_05.py

Pictures (all named ag_*.png):
  Tool Calling:             anatomy of a call, the checks before it runs
  The Agent Loop:           tokens of each turn, the ways out of the loop
  A Server for Tools (MCP): host, clients and servers, three messages
  Memory and Context:       the order of the context, three ways to choose
  Several Agents:           contexts of one agent and of helpers, chains of steps

The bars of ag_loop_growth and the counts of ag_three_ways are the output of the two lab
scripts, copied by hand: whoever changes a script has to change them here. The curves of
ag_chain are p to the power of n. The other pictures are drawings.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

from _look import each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown
MONO = "DejaVu Sans Mono"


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


def box(ax, P, x, y, w, h, colour, fill=0.14, lw=1.5, dashed=False, r=1.0):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=lw,
        linestyle=(0, (4, 3)) if dashed else "-"))


def put(ax, x, y, text, colour, size=10.5, bold=False, mono=False, ha="center"):
    extra = {"family": MONO} if mono else {}
    return ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va="center",
                   fontweight="bold" if bold else "normal", linespacing=1.35, **extra)


def line(ax, colour, xs, ys, lw=1.8, dashed=False):
    ax.plot(xs, ys, color=colour, linewidth=lw, solid_capstyle="round",
            linestyle=(0, (4, 2.5)) if dashed else "-")


def arrow(ax, colour, start, end, lw=1.8, bend=0.0):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13, color=colour,
                                 linewidth=lw, shrinkA=0, shrinkB=0,
                                 connectionstyle=f"arc3,rad={bend}"))


# ============================================================
# Tool Calling
# ============================================================

def draw_anatomy(P):
    """The three parts of a tool description, and where each one returns in the call."""
    fig, ax = canvas(31.6)
    put(ax, 0.8, 1.6, "Your code describes the tool", P.text, 11.5, bold=True, ha="left")
    put(ax, 38, 1.6, "The model writes a call", P.text, 11.5, bold=True, ha="left")
    parts = [("name", "search_firewall_log", P.c1, 4.2, 5.4),
             ("description", "Counts the connections of\none source address. Use it to\nsee what an address did here.", P.c4, 11.2, 9.0),
             ("parameters", "ip: string, required\nhours: integer, required", P.c2, 21.8, 7.4)]
    for name, text, colour, y, h in parts:
        box(ax, P, 0.8, y, 29.4, h, colour)
        put(ax, 2.2, y + 1.7, name, ink(P, colour), bold=True, ha="left")
        put(ax, 2.2, y + 1.7 + (h - 1.7) / 2, text, P.text, 10, ha="left", mono=name != "description")
    box(ax, P, 38, 4.2, 27.2, 25, P.line_strong, 0.08)
    for y, text, colour in [(7, '"tool":', P.c1), (10, ' "search_firewall_log"', P.c1),
                            (20.4, '"arguments":', P.c2), (23.2, ' "ip": "198.51.100.23"', P.c2),
                            (26, ' "hours": 24', P.c2)]:
        put(ax, 39.4, y, text, ink(P, colour), 10.5, mono=True, ha="left")
    put(ax, 39.4, 15.2, "chosen by reading\nthe description", ink(P, P.c4), 10.5, ha="left")
    arrow(ax, P.c1, (30.2, 6.9), (38, 8.4))
    arrow(ax, P.c4, (30.2, 15.7), (38, 15.2))
    arrow(ax, P.c2, (30.2, 25.5), (38, 23.4))
    save(fig, "ag_anatomy", P)


def draw_checks(P):
    """Four questions on the way of a call; a no goes back as text."""
    fig, ax = canvas(26.6)
    box(ax, P, 0.8, 5.6, 10.4, 7.4, P.c1)
    put(ax, 6, 9.3, "The model\nwrites text", P.text, 10, bold=True)
    names = ["Is it\nJSON?", "Does the\ntool exist?", "Do the\narguments\nfit?", "May it run\nwithout a\nperson?"]
    x = 14.0
    for i, name in enumerate(names):
        arrow(ax, P.dim, (x - (2.8 if i == 0 else 1.9), 9.3), (x, 9.3))
        box(ax, P, x, 4.6, 9.2, 9.4, P.line_strong, 0.08)
        put(ax, x + 4.6, 9.3, name, P.text, 10)
        line(ax, P.bad, [x + 4.6, x + 4.6], [14, 20.6], 1.6)
        put(ax, x + 5.6, 16.4, "no", P.bad, 10, bold=True, ha="left")
        x += 11.1
    arrow(ax, P.good, (x - 1.9, 9.3), (x, 9.3), 2.2)
    box(ax, P, x, 5.6, 6.8, 7.4, P.good)
    put(ax, x + 3.4, 9.3, "Run", P.good, 11.5, bold=True)
    put(ax, 35.5, 2.0, "yes to all four", P.good, 10.5, bold=True)
    line(ax, P.bad, [51.9, 6], [20.6, 20.6], 1.6)
    arrow(ax, P.bad, (6, 20.6), (6, 13), 1.6)
    put(ax, 29, 23.6, "an ERROR text goes back, and the model can repair its call", P.bad, 10.5)
    save(fig, "ag_checks", P)


# ============================================================
# The Agent Loop
# ============================================================

def draw_loop_growth(P):
    """What each call of Task 1 sends: the part that went out before, and the new part."""
    sent = [204, 242, 288, 647, 684]
    did = ["reputation", "firewall", "logins", "user", "answer"]
    old = [0] + sent[:-1]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.5))
    x = np.arange(5)
    ax.bar(x, old, 0.62, color=P.soft(P.c1, 0.55), label="sent before, sent again")
    ax.bar(x, [s - o for s, o in zip(sent, old)], 0.62, bottom=old, color=P.c2, label="new in this turn")
    for i, s in enumerate(sent):
        ax.text(i, s + 14, str(s), ha="center", va="bottom", color=P.text, fontsize=11, fontweight="bold")
    ax.set_xticks(x, [f"turn {i + 1}\n{d}" for i, d in enumerate(did)])
    ax.set_ylabel("tokens in the call")
    ax.set_ylim(0, 800)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left")
    save(fig, "ag_loop_growth", P)


def draw_ways_out(P):
    """The loop in the middle, one good way out and four stops."""
    fig, ax = canvas(31)
    cx, cy, r = 14.5, 15.5, 9.6
    ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=P.line_strong, linewidth=2, linestyle=(0, (4, 3))))
    for x, y, title, text, colour in [(cx, cy - r, "Model", "writes a call", P.c1),
                                      (cx, cy + r, "Program", "checks and runs it", P.c2)]:
        box(ax, P, x - 9, y - 3.1, 18, 6.2, P.card, 1.0, 0)
        box(ax, P, x - 9, y - 3.1, 18, 6.2, colour, 0.2)
        put(ax, x, y - 1.1, title, ink(P, colour), 11, bold=True)
        put(ax, x, y + 1.3, text, P.text, 10)
    arrow(ax, P.dim, (cx + r, cy - 0.5), (cx + r, cy + 1.6), 2)
    arrow(ax, P.dim, (cx - r, cy + 0.5), (cx - r, cy - 1.6), 2)
    put(ax, cx, cy, "one turn", P.dim, 10.5)
    rows = [("The model answers", "the good end", P.good), ("Turn limit", "for example 8 turns", P.warn),
            ("Budget", "tokens, dollars or minutes", P.warn), ("No progress", "the same call for the third time", P.warn),
            ("A person is needed", "the action cannot be undone", P.bad)]
    for i, (title, text, colour) in enumerate(rows):
        y = 1 + i * 5.9
        box(ax, P, 36.5, y, 28.7, 4.9, colour, 0.12)
        put(ax, 38, y + 1.5, title, colour, 10.5, bold=True, ha="left")
        put(ax, 38, y + 3.5, text, P.text, 10, ha="left")
        arrow(ax, colour, (31, y + 2.45), (36.5, y + 2.45), 1.6)
    line(ax, P.dim, [31, 31], [3.45, 27.05], 1.6)
    line(ax, P.dim, [cx + r + 1.4, 31], [cy - 0.25, cy - 0.25], 1.6)
    save(fig, "ag_ways_out", P)


# ============================================================
# A Server for Tools (MCP)
# ============================================================

def draw_host(P):
    """One host with two clients; one server on the same computer, one on the network."""
    fig, ax = canvas(30)
    box(ax, P, 0.8, 0.8, 31.4, 28.2, P.line_strong, 0.06)
    put(ax, 2.6, 3.4, "Host: the AI application", P.text, 11.5, bold=True, ha="left")
    box(ax, P, 2.6, 6.6, 11.4, 19.4, P.c1)
    put(ax, 8.3, 16.3, "The model\nand your\nloop", P.text, 10.5, bold=True)
    for y, name, colour in [(6.6, "Client 1", P.c2), (18.6, "Client 2", P.c3)]:
        box(ax, P, 19.6, y, 10.8, 7.4, colour)
        put(ax, 25, y + 3.7, name, ink(P, colour), 10.5, bold=True)
        arrow(ax, P.dim, (14, y + 3.7), (19.6, y + 3.7), 1.6)
    for y, colour, text, wire in [(5.6, P.c2, "a child process on\nthe same computer", "stdio"),
                                  (17.6, P.c3, "a web service,\nwith a login", "HTTP")]:
        box(ax, P, 45, y, 20.2, 9.4, colour)
        put(ax, 55.1, y + 2.4, "Tool server", ink(P, colour), 11, bold=True)
        put(ax, 55.1, y + 6.2, text, P.text, 10)
        arrow(ax, colour, (38, y + 4.7), (45, y + 4.7), 2.2)
        arrow(ax, colour, (38, y + 4.7), (30.4, y + 4.7), 2.2)
        put(ax, 38.6, y + 2.9, wire, ink(P, colour), 10.5, bold=True)
    save(fig, "ag_host", P)


def draw_wire(P):
    """Client and server as two upright lines with three pairs of messages between them."""
    fig, ax = canvas(35.4)
    left, right = 16, 50
    for x, name, colour in [(left, "Client", P.c1), (right, "Server", P.c2)]:
        box(ax, P, x - 7, 0.8, 14, 4.4, colour, 0.2)
        put(ax, x, 3, name, ink(P, colour), 11.5, bold=True)
        line(ax, P.line_strong, [x, x], [5.2, 34.6], 1.6)
    rows = [("server/discover", "version, abilities, name", "Who are you?", "optional"),
            ("tools/list", "names, descriptions, schemas", "What can\nyou do?", "often cached"),
            ("tools/call", "the result as text", "Do it", "for every use")]
    for i, (ask, back, plain, note) in enumerate(rows):
        y = 10 + i * 9.4
        arrow(ax, P.c1, (left, y), (right, y), 2)
        arrow(ax, P.c2, (right, y + 4.2), (left, y + 4.2), 2)
        put(ax, 33, y - 1.4, ask, ink(P, P.c1), 11, bold=True, mono=True)
        put(ax, 33, y + 2.7, back, P.text, 10)
        put(ax, left - 1.6, y + 2, plain, P.text, 10.5, bold=True, ha="right")
        put(ax, right + 1.6, y + 2, note, P.dim, 10, ha="left")
    save(fig, "ag_wire", P)


# ============================================================
# Memory and Context
# ============================================================

def draw_context_order(P):
    """The parts of one call from top to bottom, with where each comes from."""
    fig, ax = canvas(34.6)
    put(ax, 14.4, 1.6, "One call, from top to bottom", P.text, 11.5, bold=True)
    put(ax, 32, 1.6, "Where your program gets it", P.text, 11.5, bold=True, ha="left")
    rows = [("Instructions and tools", 5.0, P.c1, "your code, the same in every call"),
            ("Notes that fit the task", 4.4, P.c4, "a file, a database or a vector store"),
            ("Summary of old turns", 4.4, P.c3, "written once, when the text grew long"),
            ("The last turns, word for word", 8.6, P.c2, "the list in memory"),
            ("New question or tool result", 4.6, P.good, "just arrived")]
    y = 3.8
    for name, h, colour, source in rows:
        box(ax, P, 0.8, y, 27.4, h, colour, 0.2)
        put(ax, 14.5, y + h / 2, name, P.text, 10.5, bold=True)
        line(ax, colour, [28.2, 31], [y + h / 2, y + h / 2], 1.6)
        put(ax, 32, y + h / 2, source, P.text, 10.5, ha="left")
        y += h + 0.7
    save(fig, "ag_context_order", P)


def draw_three_ways(P):
    """Which of the three facts of the lab reach the model under each strategy."""
    fig, ax = canvas(25.4)
    facts = ["22:05\ndecoy web-07", "00:50\nmanager Dana", "01:52\nlogin of j.weber"]
    for i, fact in enumerate(facts):
        put(ax, 27 + i * 15.6, 2.6, fact, P.text, 10)
    rows = [("Drop the oldest", "180 tokens", [0, 0, 1]), ("Summarise", "207 tokens", [0, 1, 1]),
            ("Keep notes", "189 tokens", [1, 1, 1])]
    for r, (name, size, there) in enumerate(rows):
        y = 6 + r * 6.4
        put(ax, 0.8, y + 1.5, name, P.text, 11, bold=True, ha="left")
        put(ax, 0.8, y + 4, size, P.dim, 10, ha="left")
        for i, ok in enumerate(there):
            colour = P.good if ok else P.bad
            box(ax, P, 20 + i * 15.6, y, 14, 5.2, colour, 0.22 if ok else 0.05, dashed=not ok)
            put(ax, 27 + i * 15.6, y + 2.6, "still there" if ok else "lost", colour, 10.5, bold=True)
    save(fig, "ag_three_ways", P)


# ============================================================
# Several Agents
# ============================================================

def draw_contexts(P):
    """One context that holds all logs, against helpers that hand back one line."""
    fig, ax = canvas(33)
    put(ax, 11, 1.6, "One agent", P.text, 11.5, bold=True)
    box(ax, P, 1, 3.8, 20, 28, P.line_strong, 0.05)
    colours = [P.c1, P.c2, P.c3, P.c4]
    for i, colour in enumerate(colours):
        for k in range(3):
            ax.add_patch(Rectangle((2.6, 5.4 + i * 6.5 + k * 1.9), 16.8, 1.3, facecolor=P.soft(colour, 0.6), edgecolor="none"))
    put(ax, 45, 1.6, "An orchestrator and four helpers", P.text, 11.5, bold=True)
    box(ax, P, 32, 3.8, 26, 7.6, P.line_strong, 0.05)
    put(ax, 45, 6, "a plan and four short reports", P.text, 10)
    for i, colour in enumerate(colours):
        ax.add_patch(Rectangle((33.8 + i * 5.8, 8.2), 5, 1.5, facecolor=P.soft(colour, 0.6), edgecolor="none"))
        x = 26 + i * 10
        box(ax, P, x, 20.6, 8.2, 11.2, colour, 0.10)
        for k in range(3):
            ax.add_patch(Rectangle((x + 1.2, 22.4 + k * 2.9), 5.8, 1.6, facecolor=P.soft(colour, 0.6), edgecolor="none"))
        arrow(ax, colour, (x + 4.1, 20.6), (36.3 + i * 5.8, 11.4), 1.7)
    put(ax, 45, 16.0, "one line comes back", P.text, 10).set_bbox(
        dict(facecolor=P.card, edgecolor="none", pad=3))
    save(fig, "ag_contexts", P)


def draw_chain(P):
    """The chance that every step of a chain was right."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.6))
    n = np.arange(1, 31)
    for p, colour in [(0.99, P.c1), (0.95, P.c3), (0.90, P.c2)]:
        ax.plot(n, 100 * p ** n, color=colour)
        ax.text(30.4, 100 * p ** 30, f"{p:.0%} per step", color=ink(P, colour), va="center", fontsize=10.5, fontweight="bold")
    ax.plot([20], [100 * 0.95 ** 20], "o", color=P.c3, markersize=8)
    ax.annotate("20 steps: 36%", (20, 100 * 0.95 ** 20), xytext=(19.2, 55), color=P.text, fontsize=11,
                fontweight="bold", arrowprops=dict(arrowstyle="-", color=P.dim))
    ax.set_xlim(1, 36.5)
    ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
    ax.set_ylim(0, 103)
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("steps in the chain")
    ax.set_ylabel("no wrong step at all")
    save(fig, "ag_chain", P)


if __name__ == "__main__":
    for P in each_look():
        for draw in (draw_anatomy, draw_checks, draw_loop_growth, draw_ways_out, draw_host, draw_wire,
                     draw_context_order, draw_three_ways, draw_contexts, draw_chain):
            draw(P)
    print("10 pictures, each in two looks")
