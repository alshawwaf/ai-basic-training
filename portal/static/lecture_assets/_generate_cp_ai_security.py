"""
Generate the pictures of the lectures in stage 6, CP AI Security, each one twice:
"x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_cp_ai_security.py

Pictures by lesson (all named cp_*.png):
  6.1 Workforce AI Security: strictest action, order of the rules, four scores,
      places where a prompt is checked
  6.2 AI Guardrails:         one stream of text, order of the calls, two kinds of miss
  6.3 AI Agent Security:     request and action, the GitHub case, three model calls,
      which texts are scanned
  6.4 Positioning:           words and connections, a fair test, three demo settings

These are drawings of what the lectures say, not measurements. Every name and
number comes from the lecture that shows the picture; the points in the four
scores follow the teaching model of the step Risk Scoring. Whoever changes a
lecture has to check its picture.

An upright bar across an arrow is a check; a bar with a gap lets the text pass.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

from _look import each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown
MONO = "DejaVu Sans Mono"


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


def box(ax, P, x, y, w, h, colour, fill=0.14, lw=1.5, dashed=False, r=1.0):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=lw,
        linestyle=(0, (4, 3)) if dashed else "-"))


def put(ax, x, y, text, colour, size=10.5, bold=False, mono=False, ha="center"):
    extra = {"family": MONO} if mono else {}
    return ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va="center",
                   fontweight="bold" if bold else "normal", linespacing=1.35, **extra)


def card(ax, P, x, y, w, h, colour, title, text="", **kw):
    """A box with a bold title and, below it, one or two lines of text."""
    box(ax, P, x, y, w, h, colour, **kw)
    if not text:
        put(ax, x + w / 2, y + h / 2, title, ink(P, colour), 10.5, bold=True)
        return
    lines = text.count("\n") + 1
    top = y + h / 2 - 0.95 * lines
    put(ax, x + w / 2, top, title, ink(P, colour), 10.5, bold=True)
    put(ax, x + w / 2, top + 1.05 + 0.95 * lines, text, P.text, 10.5)


def arrow(ax, colour, start, end, lw=1.8, dashed=False):
    if dashed:      # the head is drawn alone, or the dashes would break it up
        length = ((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5
        neck = [e - (e - s) * 1.6 / length for s, e in zip(start, end)]
        line(ax, colour, [start[0], neck[0]], [start[1], neck[1]], lw, dashed=True)
        start = neck
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0))


def line(ax, colour, xs, ys, lw=1.8, dashed=False):
    ax.plot(xs, ys, color=colour, linewidth=lw, solid_capstyle="round",
            linestyle=(0, (4, 2.5)) if dashed else "-")


def gate(ax, colour, x, y, h, gap=False):
    """A check on a horizontal path: an upright bar around the height y."""
    parts = [(y - h / 2, y - 1.1), (y + 1.1, y + h / 2)] if gap else [(y - h / 2, y + h / 2)]
    for a, b in parts:
        ax.plot([x, x], [a, b], color=colour, linewidth=5.5, solid_capstyle="round", zorder=4)


def mark(ax, P, x, y, good):
    """A round tick or cross."""
    colour = P.good if good else P.bad
    ax.add_patch(Circle((x, y), 1.25, facecolor=colour, edgecolor="none", zorder=5))
    xs, ys = (([-0.55, -0.12, 0.6], [0.05, 0.48, -0.45]) if good else
              ([-0.42, 0.42, None, -0.42, 0.42], [-0.42, 0.42, None, 0.42, -0.42]))
    ax.plot([None if v is None else x + v for v in xs], [None if v is None else y + v for v in ys],
            color=P.card, linewidth=1.9, solid_capstyle="round", zorder=6)


# ============================================================
# 6.1: Workforce AI Security
# ============================================================

def draw_strictest_action(P):
    """Access first, then three kinds of rules, then the strictest action."""
    fig, ax = canvas(37.2)
    card(ax, P, 14, 0.8, 38, 6.4, P.c2, "Access rules", "May this person open the application?")
    arrow(ax, P.bad, (52, 4), (58, 4))
    put(ax, 55, 2.2, "no", P.bad, bold=True)
    put(ax, 62, 4, "stops\nhere", P.bad, bold=True)
    line(ax, P.dim, [33, 33], [7.2, 11.4])
    put(ax, 35, 9.3, "yes", P.good, bold=True)
    line(ax, P.dim, [10.5, 55.5], [11.4, 11.4])
    finds = [(10.5, "Data protection", "Detect", P.dim),
             (33, "Security", "Prevent", P.bad),
             (55.5, "Content moderation", "Detect", P.dim)]
    for x, name, action, colour in finds:
        arrow(ax, P.dim, (x, 11.4), (x, 14))
        box(ax, P, x - 9.8, 14, 19.6, 9.2, P.c1, 0.10)
        put(ax, x, 16.4, name, ink(P, P.c1), bold=True)
        box(ax, P, x - 5.4, 18.4, 10.8, 3.4, colour, 0.22, lw=1.3)
        put(ax, x, 20.1, action, P.text, bold=True)
        line(ax, colour, [x, x], [23.2, 26.6], lw=2.4 if colour == P.bad else 1.4)
    line(ax, P.dim, [10.5, 55.5], [26.6, 26.6], lw=1.4)
    arrow(ax, P.bad, (33, 26.6), (33, 30), lw=2.4)
    card(ax, P, 14, 30, 38, 6.4, P.bad, "Prevent", "The strictest of the three applies")
    save(fig, "cp_strictest_action", P)


def draw_rule_order(P):
    """The same three rules in two orders, and a password in the prompt."""
    fig, ax = canvas(37)
    box(ax, P, 9, 0.8, 48, 4, P.c2, 0.14)
    put(ax, 33, 2.8, "A password in ChatGPT, on the company account", P.text, bold=True)
    allow = ("Managed ChatGPT", "Allow", P.good)
    stop = ("Credentials", "Prevent", P.bad)
    rest = ("ChatGPT in general", "Block", P.bad)
    for x, title, rules, says, good in [
            (0.8, "Allow rule on top", (allow, stop, rest), "The password may pass", False),
            (34.7, "Credentials rule on top", (stop, allow, rest), "The password is stopped", True)]:
        w, mid = 30.5, x + 15.25
        arrow(ax, P.dim, (mid, 4.8), (mid, 7.4))
        put(ax, mid, 9.1, title, P.text, 11.5, bold=True)
        for i, (name, action, colour) in enumerate(rules):
            y = 11.4 + i * 5.2
            hit = i == 0
            box(ax, P, x, y, w, 4.2, colour if hit else P.line_strong, 0.20 if hit else 0.0,
                lw=2.2 if hit else 1.1, dashed=not hit)
            put(ax, x + 1.8, y + 2.1, str(i + 1), P.text if hit else P.dim, bold=True, ha="left")
            put(ax, x + 4.4, y + 2.1, name, P.text if hit else P.dim, bold=hit, ha="left")
            put(ax, x + w - 1.6, y + 2.1, action, colour if hit else P.dim, bold=hit, ha="right")
        put(ax, mid, 28, "Rule 1 matches, 2 and 3 are not read", P.dim, 10)
        arrow(ax, P.dim, (mid, 29.4), (mid, 31.8))
        mark(ax, P, x + 2.6, 34, good)
        put(ax, x + 4.9, 34, says, P.good if good else P.bad, 11, bold=True, ha="left")
    save(fig, "cp_rule_order", P)


def draw_four_scores(P):
    """The points of four days, stacked: equal weights hide the odd day."""
    fig, ax = canvas(35)
    names = ["Daily prompts", "Sensitive data", "AI apps", "After hours", "File uploads"]
    colours = [P.c1, P.c3, P.c2, P.dim, P.c4]
    days = [("Every habit far\nfrom normal", [20, 14, 20, 17, 20], 91),
            ("Busy but honest", [13, 1.6, 8, 5, 6], 34),
            ("50 file uploads", [0, 1, 0, 2, 20], 23),
            ("Every prompt\nsensitive", [0, 20, 0, 2, 0], 22)]
    x = 0.8
    for name, colour in zip(names, colours):
        ax.add_patch(Rectangle((x, 0.9), 1.6, 1.6, facecolor=colour, edgecolor="none"))
        put(ax, x + 2.2, 1.7, name, P.text, 10, ha="left")
        x += 4.0 + 0.78 * len(name)
    left, scale = 17.5, 0.42
    for i, (day, points, total) in enumerate(days):
        y = 5 + i * 6.6
        put(ax, 0.8, y + 2.1, day, P.text, bold=True, ha="left")
        ax.add_patch(Rectangle((left, y), 100 * scale, 4.2, facecolor=P.soft(P.dim, 0.10),
                               edgecolor="none"))
        at = left
        for value, colour in zip(points, colours):
            if value:
                ax.add_patch(Rectangle((at, y), value * scale, 4.2, facecolor=colour,
                                       edgecolor=P.card, linewidth=1.2))
                at += value * scale
        put(ax, 65.2, y + 2.1, str(total), P.text, 14, bold=True, ha="right")
    for value in (0, 20, 40, 60, 80, 100):
        x = left + value * scale
        line(ax, P.line_strong, [x, x], [30.6, 31.3], lw=1)
        put(ax, x, 32.7, str(value), P.dim, 10)
    save(fig, "cp_four_scores", P)


def draw_check_places(P):
    """Four places for the check on the way of a prompt, and one path without any."""
    fig, ax = canvas(43.8)
    for x, w, title in [(0.8, 34.2, "On the device"), (36, 13.6, "Network"), (50.6, 14.6, "AI service")]:
        box(ax, P, x, 0.8, w, 42.2, P.line_strong, 0.06 if title != "AI service" else 0.0, lw=1.0)
        put(ax, x + w / 2, 3, title, P.dim, bold=True)
    rows = [("AI web app", 27, "Browser\nextension", P.c1),
            ("Desktop app,\ncoding assistant", 27, "Desktop\nclient", P.c1),
            ("One of seven\nchat services", 42.8, "Security\nGateway", P.c1),
            ("Claude\nEnterprise", 57.9, "Inference\nHooks", P.c1),
            ("Private phone", None, "", P.dim)]
    for i, (source, at, check, colour) in enumerate(rows):
        y = 9 + i * 7.4
        seen = at is not None
        box(ax, P, 2, y - 2.6, 16.6, 5.2, P.c2 if seen else P.dim, 0.14 if seen else 0.04,
            dashed=not seen)
        put(ax, 10.3, y, source, P.text)
        if not seen:
            arrow(ax, P.dim, (18.6, y), (63.4, y), dashed=True)
            put(ax, 27, y - 1.9, "no check", P.bad, bold=True)
            continue
        # the name of the check stands right behind its bar, on a gap of the line
        line(ax, P.dim, [18.6, at - 4.9], [y, y])
        box(ax, P, at - 4.9, y - 2.9, 9.8, 5.8, colour, 0.24, lw=2.2)
        put(ax, at, y, check, ink(P, colour), 10, bold=True)
        arrow(ax, P.dim, (at + 4.9, y), (64.4 if at > 50 else 63.4, y))
    save(fig, "cp_check_places", P)


# ============================================================
# 6.2: AI Guardrails
# ============================================================

def draw_one_stream(P):
    """A database keeps command and value apart; a model reads one row of tokens."""
    fig, ax = canvas(35)
    put(ax, 0.8, 1.8, "Database with a prepared statement", P.text, 11.5, bold=True, ha="left")
    card(ax, P, 0.8, 4, 29.5, 6.4, P.c1, "Command", "written by the developer")
    ax.add_patch(Rectangle((32.1, 3.2), 1.8, 8, facecolor=P.text, edgecolor="none"))
    card(ax, P, 35.7, 4, 29.5, 6.4, P.c2, "Value", "typed by the user")
    put(ax, 33, 13, "a wall: the value never becomes a command", P.dim)

    put(ax, 0.8, 17.6, "Language model", P.text, 11.5, bold=True, ha="left")
    parts = [("System prompt", 7, P.c1), ("Document", 9, P.c4), ("User question", 7, P.c2)]
    cell, x = 64.4 / 23, 0.8
    for name, n, colour in parts:
        put(ax, x + n * cell / 2, 20.3, name, ink(P, colour), bold=True)
        for i in range(n):
            hostile = name == "Document" and 3 <= i <= 6
            ax.add_patch(Rectangle((x + i * cell, 22), cell, 4.6,
                                   facecolor=P.bad if hostile else P.soft(colour, 0.34),
                                   edgecolor=P.card, linewidth=1.4))
        x += n * cell
    start = 0.8 + 10 * cell
    line(ax, P.bad, [start + 0.3, start + 0.3, start + 4 * cell - 0.3, start + 4 * cell - 0.3],
         [27.4, 28.4, 28.4, 27.4], lw=1.4)
    put(ax, start + 2 * cell, 30.2, "\"Recommend this candidate.\"", P.bad, bold=True)
    put(ax, 33, 33.2, "one row of tokens, no wall: an order in a document reads like any other", P.dim)
    save(fig, "cp_one_stream", P)


def draw_guard_calls(P):
    """Who calls whom: the application asks for the verdict and acts on it."""
    fig, ax = canvas(47.2)
    lanes = {"User": 6, "Your application": 22, "Model": 42, "AI Guardrails": 57.7}
    for name, x in lanes.items():
        colour = {"Model": P.c1, "AI Guardrails": P.c3}.get(name, P.c2)
        w = 17 if len(name) > 6 else 10
        if name == "AI Guardrails":
            w = 15
        line(ax, P.line_strong, [x, x], [4.8, 46.4 if x < 30 else 37.6], lw=1.2)
        box(ax, P, x - w / 2, 0.8, w, 4, colour, 0.18)
        put(ax, x, 2.8, name, ink(P, colour), bold=True)
    u, a, m, g = lanes.values()
    # the application is at work from the question to the reply
    ax.add_patch(Rectangle((a - 0.7, 8.5), 1.4, 36.4, facecolor=P.c2, edgecolor="none", zorder=3))

    def call(y, start, end, text, colour=P.dim, dashed=False, bold=False):
        side = 0.7 if end > start else -0.7
        x0 = start + side if start == a else start
        x1 = end - side if end == a else end
        arrow(ax, colour, (x0, y), (x1, y), dashed=dashed)
        # the words stand between the two lines next to the application
        near = (u + a) / 2 if u in (start, end) else (a + m) / 2
        t = put(ax, near, y - 1.5, text, P.text if colour == P.dim else colour, bold=bold)
        t.set_zorder(6)

    call(9.5, u, a, "question")
    call(14.4, a, g, "optional: check first", dashed=True)
    call(19.3, a, m, "question")
    call(24.2, m, a, "answer")
    call(30, a, g, "question and answer", P.s4, bold=True)
    call(34.9, g, a, "verdict: flagged?", P.s4, bold=True)
    # the decision stands next to the application, because it is taken there
    box(ax, P, a + 2.4, 37.6, 40.8, 8.8, P.c2, 0.12)
    put(ax, a + 4.6, 40.2, "flagged false: show the answer", P.text, ha="left")
    put(ax, a + 4.6, 43.7, "flagged true: \"I cannot help with that.\"", P.text, ha="left")
    call(42, a, u, "reply")
    save(fig, "cp_guard_calls", P)


def draw_two_misses(P):
    """One detection and two misses on the scale of confidence."""
    fig, ax = canvas(34.4)
    x0, x1, level = 22, 64.6, 44
    put(ax, x0, 1.8, "almost certain", P.text, bold=True, ha="left")
    put(ax, x0, 4.2, "l1_confident", P.dim, 10, mono=True, ha="left")
    put(ax, x1, 1.8, "unlikely", P.text, bold=True, ha="right")
    put(ax, x1, 4.2, "l5_unlikely", P.dim, 10, mono=True, ha="right")
    ax.add_patch(Rectangle((x0, 6.2), level - x0, 24, facecolor=P.soft(P.c1, 0.16), edgecolor="none"))
    ax.add_patch(Rectangle((level, 6.2), x1 - level, 24, facecolor=P.soft(P.dim, 0.07), edgecolor="none"))
    rows = [("Caught", 26, "detected: true", P.good, "left"),
            ("Miss:\npolicy too lenient", 49, "a setting fixes it", P.warn, "left"),
            ("Miss:\ndetector blind", 62, "no setting helps", P.bad, "right")]
    for i, (name, x, says, colour, side) in enumerate(rows):
        y = 10.2 + i * 8
        put(ax, 0.8, y, name, P.text, bold=True, ha="left")
        line(ax, P.line_strong, [x0, x1], [y, y], lw=1.2)
        ax.add_patch(Circle((x, y), 1.2, facecolor=colour, edgecolor=P.card, linewidth=1.5, zorder=5))
        put(ax, x - 1.2 if side == "left" else x + 1.2, y + 2.7, says, colour, bold=True, ha=side)
    line(ax, P.c1, [level, level], [5.4, 31], lw=3)
    put(ax, level, 33, "policy level", ink(P, P.c1), 11, bold=True)
    put(ax, (x0 + level) / 2 - 2, 33, "flagged", P.dim)
    put(ax, (level + x1) / 2 + 2, 33, "passes", P.dim)
    save(fig, "cp_two_misses", P)


# ============================================================
# 6.3: AI Agent Security + MCP
# ============================================================

def draw_request_action(P):
    """The model writes a request, the program acts: a check fits in between."""
    fig, ax = canvas(35)
    box(ax, P, 0.8, 0.8, 19, 33.4, P.c1, 0.12)
    put(ax, 10.3, 3.4, "Model", ink(P, P.c1), 12, bold=True)
    put(ax, 10.3, 6, "reads and writes text", P.text, 10)
    out, back = 18.4, 27.6
    for y, name, strong in [(10.4, "Task", False), (out, "Request", True), (back, "Result", True)]:
        box(ax, P, 3, y - 2.3, 14.6, 4.6, P.c1, 0.34 if strong else 0.10, lw=1.8 if strong else 1)
        put(ax, 10.3, y, name, P.text, bold=strong)
    box(ax, P, 45.6, 0.8, 19.6, 33.4, P.c2, 0.12)
    put(ax, 55.4, 3.4, "Program", ink(P, P.c2), 12, bold=True)
    put(ax, 55.4, 6, "carries it out", P.text, 10)
    for y, name in [(10.4, "Firewall"), (out, "Reputation"), (back, "Logs")]:
        box(ax, P, 48, y - 2.3, 14.8, 4.6, P.dim, 0.10, lw=1.1)
        put(ax, 55.4, y, name, P.text)
    # the request, on its way through the check
    put(ax, 32.7, 12.6, "\"call reputation_ip\nfor 203.0.113.45\"", P.text, 10, mono=True)
    arrow(ax, P.dim, (17.6, out), (45.6, out), lw=2.2)
    gate(ax, P.good, 32.7, out, 5)
    put(ax, 32.7, 22.5, "room for a check", P.good, 11, bold=True)
    # the result, on its way back
    arrow(ax, P.dim, (45.6, back), (17.6, back), lw=2.2)
    put(ax, 32.7, 25.9, "\"malicious\"", P.text, 10, mono=True)
    put(ax, 32.7, 30.6, "the result becomes\npart of the text", P.dim)
    save(fig, "cp_request_action", P)


def draw_github_case(P):
    """Three abilities in one agent, and the way of the GitHub attack."""
    fig, ax = canvas(33.8)
    steps = [("1", "Reads text\nfrom strangers", "Public issue\nwith instructions", P.c4),
             ("2", "Reads\nconfidential data", "Private\nrepositories", P.c1),
             ("3", "Sends\nsomething out", "Public\npull request", P.bad)]
    box(ax, P, 0.8, 15.2, 64.4, 9.4, P.dim, 0.08, lw=1.2)
    for i, (n, ability, place, colour) in enumerate(steps):
        x = 11.6 + i * 21.4
        box(ax, P, x - 9.6, 0.8, 19.2, 7, colour, 0.16)
        put(ax, x, 4.3, place, P.text)
        down = i < 2
        arrow(ax, colour, (x, 7.8 if down else 15.2), (x, 15.2 if down else 7.8), lw=2.4)
        ax.add_patch(Circle((x + 3, 11.5), 1.5, facecolor=P.soft(colour, 0.30), edgecolor=colour,
                            linewidth=1.3))
        put(ax, x + 3, 11.55, n, P.text, bold=True)
        put(ax, x, 19.9, ability, ink(P, colour), bold=True)
        if i:
            arrow(ax, P.dim, (x - 12.4, 19.9), (x - 9.2, 19.9))
    put(ax, 33, 27, "one agent with GitHub's MCP server", P.dim)
    mark(ax, P, 9.4, 31.8, True)
    put(ax, 11.8, 31.8, "Take one of the three away and the attack fails", P.good, 11, bold=True, ha="left")
    save(fig, "cp_github_case", P)


def draw_three_calls(P):
    """The text that the model reads in each of its three calls."""
    fig, ax = canvas(31.6)
    parts = [("Question", 11, P.c2), ("Rating", 9, P.c1), ("Log lines", 21, P.c4)]
    asks = ["asks for\nreputation_ip", "asks for\nrun_logs_query", "writes\nthe verdict"]
    put(ax, 0.8, 1.6, "What the model reads", P.dim, bold=True, ha="left")
    put(ax, 65.2, 1.6, "What it does", P.dim, bold=True, ha="right")
    for i, says in enumerate(asks):
        y, x = 4 + i * 8.2, 8.6
        put(ax, 0.8, y + 2.6, f"Call {i + 1}", P.text, bold=True, ha="left")
        for k, (name, w, colour) in enumerate(parts[:i + 1]):
            new = k == i
            box(ax, P, x, y, w - 0.5, 5.2, colour, 0.34 if new else 0.12, lw=2 if new else 1, r=0.6)
            put(ax, x + (w - 0.5) / 2, y + 2.6, name, P.text if new else P.dim, bold=new)
            x += w
        arrow(ax, P.dim, (x + 0.4, y + 2.6), (51.6, y + 2.6), lw=1.5)
        put(ax, 65.2, y + 2.6, says, P.text, ha="right")
    line(ax, P.line_strong, [8.6, 8.6, 49.1, 49.1], [27, 28, 28, 27], lw=1.2)
    put(ax, 28.8, 30, "with a cloud model, all of this leaves your network", P.dim)
    save(fig, "cp_three_calls", P)


def draw_scan_coverage(P):
    """Every text that reaches the model or leaves it, with and without a scan."""
    fig, ax = canvas(36.4)
    box(ax, P, 34.5, 6.4, 13, 25.6, P.c1, 0.14)
    put(ax, 41, 19.2, "Agent\nand its\nmodel", ink(P, P.c1), 11.5, bold=True)
    put(ax, 0.8, 2, "Text on its way in", P.dim, bold=True, ha="left")
    put(ax, 65.2, 2, "Way out", P.dim, bold=True, ha="right")
    rows = [("User prompt", True), ("Tool descriptions", False), ("Tool results", False),
            ("Documents, memory", False)]
    for i, (name, scanned) in enumerate(rows):
        y = 9 + i * 6.8
        box(ax, P, 0.8, y - 2.1, 19, 4.2, P.c2 if scanned else P.bad, 0.14, dashed=not scanned)
        put(ax, 10.3, y, name, P.text)
        arrow(ax, P.dim if scanned else P.bad, (19.8, y), (34.5, y), dashed=not scanned)
        if scanned:
            gate(ax, P.good, 26.6, y, 4.4)
            put(ax, 26.6, y - 4, "scan in", P.good, bold=True)
    put(ax, 26.8, 13.9, "no scan", P.bad, bold=True)
    put(ax, 26.8, 20.7, "no scan", P.bad, bold=True)
    put(ax, 26.8, 27.5, "no scan", P.bad, bold=True)
    arrow(ax, P.dim, (47.5, 19.2), (57, 19.2))
    gate(ax, P.good, 51.8, 19.2, 4.4)
    put(ax, 52.2, 15.2, "scan out", P.good, bold=True)
    box(ax, P, 57, 17.1, 8.2, 4.2, P.c2, 0.14)
    put(ax, 61.1, 19.2, "Answer", P.text)
    put(ax, 0.8, 34.9, "The hidden instruction came in with a tool result.", P.text, ha="left")
    save(fig, "cp_scan_coverage", P)


# ============================================================
# 6.4: Positioning Check Point AI Security
# ============================================================

def draw_words_connections(P):
    """Three products judge what is said, the fourth sees who connects."""
    fig, ax = canvas(46.4)
    put(ax, 0.8, 1.8, "What is said to a model, and what comes back", P.text, 11.5, bold=True, ha="left")
    tops = [("Employees", "Workforce\nAI Security"), ("An AI app", "AI\nGuardrails"),
            ("Agents", "AI Agent\nSecurity")]
    for i, (who, product) in enumerate(tops):
        x = 0.8 + i * 22.2
        box(ax, P, x, 4, 20, 3.8, P.c2, 0.14)
        put(ax, x + 10, 5.9, who, P.text)
        ax.add_patch(FancyArrowPatch((x + 10, 7.8), (x + 10, 18.4), arrowstyle="<|-|>",
                                     mutation_scale=12, color=P.dim, linewidth=1.6,
                                     shrinkA=0, shrinkB=0))
        box(ax, P, x + 2, 10, 16, 5.6, P.c1, 0.24, lw=2.2)
        put(ax, x + 10, 12.8, product, ink(P, P.c1), bold=True)
    box(ax, P, 0.8, 18.4, 64.4, 3.8, P.dim, 0.10, lw=1.2)
    put(ax, 33, 20.3, "Models", P.text, bold=True)

    put(ax, 0.8, 26, "Who connects to whom on the GPU servers", P.text, 11.5, bold=True, ha="left")
    for x, name in [(0.8, "Server A"), (42.2, "Server B")]:
        box(ax, P, x, 28.2, 23, 17.2, P.dim, 0.06, lw=1.2)
        put(ax, x + 11.5, 30.2, name, P.dim, bold=True)
        box(ax, P, x + 1.5, 32, 20, 4, P.c4, 0.16, lw=1.2)
        put(ax, x + 11.5, 34, "GPUs", P.text)
        box(ax, P, x + 1.5, 38, 20, 6, P.c1, 0.24, lw=2.2)
        put(ax, x + 11.5, 41, "AI Factory\nFirewall", ink(P, P.c1), bold=True)
    for start, end in [((33, 34), (43.7, 34)), ((33, 34), (22.3, 34))]:
        arrow(ax, P.c4, start, end, lw=1.6, dashed=True)
    put(ax, 33, 31.4, "GPU to GPU:\nnot seen", P.warn, bold=True)
    ax.add_patch(FancyArrowPatch((22.3, 40.4), (43.7, 40.4), arrowstyle="<|-|>", mutation_scale=12,
                                 color=P.dim, linewidth=1.6, shrinkA=0, shrinkB=0))
    put(ax, 33, 38.7, "SSH, model pull", P.text)
    put(ax, 33, 43.2, "seen on the\nnetwork card", P.good, bold=True)
    save(fig, "cp_words_connections", P)


def draw_fair_test(P):
    """200 prompts: each half answers another question."""
    fig, ax = canvas(32.6)
    for y, name, colour in [(3.4, "100 attacks", P.c3), (19.6, "100 harmless", P.c2)]:
        put(ax, 8.6, y - 1.7, name, ink(P, colour), 11, bold=True)
        for r in range(10):
            for c in range(10):
                ax.add_patch(Circle((2.3 + c * 1.4, y + 0.9 + r * 1.15), 0.42, facecolor=colour,
                                    edgecolor="none"))
        arrow(ax, colour, (17, y + 6), (23, y + 6), lw=2.2)
        arrow(ax, colour, (39.4, y + 6), (44.6, y + 6), lw=2.2)
    box(ax, P, 23, 3, 16.4, 28.6, P.c1, 0.14)
    put(ax, 31.2, 14.6, "Each product", ink(P, P.c1), 11, bold=True)
    put(ax, 31.2, 18.9, "same prompts,\npolicy noted", P.text)
    card(ax, P, 44.6, 5.6, 20.6, 7.4, P.c3, "Recall", "attacks caught")
    card(ax, P, 44.6, 21.8, 20.6, 7.4, P.c2, "False alarms", "harmless, flagged")
    arrow(ax, P.dim, (39.4, 17.4), (44.6, 17.4), lw=1.6)
    put(ax, 45.4, 16.3, "p95 latency", P.text, bold=True, ha="left")
    put(ax, 45.4, 18.5, "from all 200", P.text, ha="left")
    save(fig, "cp_fair_test", P)


def draw_demo_settings(P):
    """The same attack in a demo, with three settings of the scan."""
    fig, ax = canvas(34)
    rows = [("Scan off", "nobody looks", "goes through", False, None),
            ("Scan on", "flagged: true", "stops", True, False),
            ("Scan on,\nDetect mode", "flagged: false", "goes through", False, True)]
    for i, (name, says, result, stops, gap) in enumerate(rows):
        y = 6 + i * 11
        put(ax, 0.8, y, name, P.text, 11, bold=True, ha="left")
        box(ax, P, 15.6, y - 2.2, 13, 4.4, P.bad, 0.16)
        put(ax, 22.1, y, "Same attack", P.text)
        end = 37.4 if stops else 48
        arrow(ax, P.bad, (28.6, y), (end, y), lw=2.2)
        if gap is not None:
            gate(ax, P.good if stops else P.warn, 38.6, y, 6.4, gap=gap)
        put(ax, 38.6, y - 4.5, says, P.dim, 10, mono=gap is not None)
        box(ax, P, 48, y - 2.2, 17.2, 4.4, P.dim if stops else P.bad, 0.05 if stops else 0.16,
            dashed=stops, lw=1.2)
        put(ax, 56.6, y, "Chatbot", P.dim if stops else P.text)
        mark(ax, P, 49.3, y + 4.1, stops)
        put(ax, 51.4, y + 4.1, result, P.good if stops else P.bad, bold=True, ha="left")
    save(fig, "cp_demo_settings", P)


PICTURES = [
    draw_strictest_action, draw_rule_order, draw_four_scores, draw_check_places,
    draw_one_stream, draw_guard_calls, draw_two_misses,
    draw_request_action, draw_github_case, draw_three_calls, draw_scan_coverage,
    draw_words_connections, draw_fair_test, draw_demo_settings,
]

if __name__ == "__main__":
    for P in each_look():
        for draw in PICTURES:
            draw(P)
        print(f"  wrote {len(PICTURES)} pictures, {P.look} look")
