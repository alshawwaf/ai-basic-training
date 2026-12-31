"""
Generate the pictures of the lesson AI Governance and Law, each one twice:
"x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s5_07.py

  Who Asks for What:         gov_force_and_detail   five documents by force and by detail
  The EU AI Act:             gov_four_steps         the four risk steps with one example each
                             gov_dates              when each group of rules starts, old and new date
  From Framework to Control: gov_four_functions     the four functions of the NIST AI RMF
                             gov_evidence           from a requirement to evidence, two halves
  The AI Inventory:          gov_inventory          five kinds of entry and how they hang together
                             gov_visible            what discovery can see and what it cannot

These are drawings of what the lectures say, not measurements. Whoever changes
a lecture has to check its picture.
"""
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from _look import each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown


def canvas(height):
    """One unit is a tenth of an inch: x from 0 to 66, y from 0 at the top."""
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


def put(ax, x, y, text, colour, size=10.5, bold=False, ha="center", va="center"):
    return ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va=va,
                   fontweight="bold" if bold else "normal", linespacing=1.35)


def arrow(ax, colour, start, end, lw=1.8):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0))


def draw_force_and_detail(P):
    """How binding a document is (upwards) and how technical (to the right)."""
    fig, ax = canvas(37)
    arrow(ax, P.dim, (6, 33), (6, 1), 1.4)
    arrow(ax, P.dim, (6, 33), (65, 33), 1.4)
    ax.text(3, 17, "more binding", color=P.dim, fontsize=10.5, rotation=90, ha="center", va="center")
    put(ax, 35, 35.3, "more technical", P.dim)
    for x, y, w, colour, name, line in [
            (8.5, 2.2, 21, P.c3, "EU AI Act", "law: fines"),
            (17.5, 9.8, 22, P.c1, "ISO/IEC 42001", "standard: certificate"),
            (29, 17.4, 21, P.c2, "NIST AI RMF", "framework: voluntary"),
            (42.5, 25, 22, P.c4, "ATLAS, OWASP", "catalogues: no duty")]:
        box(ax, P, x, y, w, 6.4, colour, 0.18, 1.8)
        put(ax, x + w / 2, y + 2.1, name, ink(P, colour), 11.5, True)
        put(ax, x + w / 2, y + 4.5, line, P.text)
    save(fig, "gov_force_and_detail", P)


def draw_four_steps(P):
    """The four risk steps, the highest at the left."""
    fig, ax = canvas(35)
    steps = [("Prohibited", P.bad, 1.0, "Reading the\nmood of staff", "banned"),
             ("High risk", P.warn, 7.0, "Sorting job\napplications", "many duties"),
             ("Transparency", P.c2, 13.0, "Chatbot on\na website", "tell people"),
             ("The rest", P.dim, 19.0, "Spam filter", "no extra duty")]
    for i, (name, colour, top, example, duty) in enumerate(steps):
        x = 0.8 + i * 16.2
        ax.add_patch(Rectangle((x, top), 15.4, 33.6 - top, facecolor=P.soft(colour, 0.15), edgecolor="none"))
        ax.add_patch(Rectangle((x, top), 15.4, 0.8, facecolor=colour, edgecolor="none"))
        put(ax, x + 7.7, top + 3.3, name, ink(P, colour), 11.5, True)
        put(ax, x + 7.7, top + 7.3, example, P.text)
        put(ax, x + 7.7, 31.4, duty, ink(P, colour), 10.5, True)
    save(fig, "gov_four_steps", P)


def draw_dates(P):
    """One bar for each group of rules, with the dates of 2024 as open marks."""
    rows = [("Eight bans, AI literacy", date(2025, 2, 2), None),
            ("General-purpose models", date(2025, 8, 2), None),
            ("Transparency", date(2026, 8, 2), None),
            ("Ninth ban", date(2026, 12, 2), None),
            ("High risk: Annex III", date(2027, 12, 2), date(2026, 8, 2)),
            ("High risk: products", date(2028, 8, 2), date(2027, 8, 2))]
    fig, ax = canvas(35)
    left, right, first, last = 22.0, 65.0, date(2025, 1, 1), date(2029, 1, 1)
    pos = lambda d: left + (d - first).days / (last - first).days * (right - left)
    for year in range(2025, 2029):
        x = pos(date(year, 1, 1))
        ax.plot([x, x], [3.6, 29.6], color=P.line_strong, linewidth=0.9)
        put(ax, x + 0.4, 2, str(year), P.dim, ha="left")
    now = date(2026, 12, 30)
    for i, (name, start, before) in enumerate(rows):
        y = 6.2 + i * 4.2
        on = start <= now
        put(ax, 20.8, y, name, P.text if on else P.dim, 10.5, on, ha="right")
        ax.add_patch(Rectangle((pos(start), y - 1.35), right - pos(start), 2.7,
                               facecolor=P.soft(P.good if on else P.dim, 0.42 if on else 0.18), edgecolor="none"))
        ax.plot([pos(start)] * 2, [y - 1.35, y + 1.35], color=P.good if on else P.dim, linewidth=3)
        if before:
            ax.plot([pos(before)], [y], marker="o", markersize=7, markerfacecolor="none",
                    markeredgecolor=P.c3, markeredgewidth=1.8)
            arrow(ax, P.c3, (pos(before) + 0.8, y), (pos(start) - 0.4, y), 1.5)
    ax.plot([pos(now)] * 2, [3.6, 29.6], color=P.text, linewidth=2)
    put(ax, pos(now), 31, "today: 30 December 2026", P.text, 10.5, True)
    ax.plot([23], [33.6], marker="o", markersize=7, markerfacecolor="none", markeredgecolor=P.c3, markeredgewidth=1.8)
    put(ax, 24.4, 33.6, "date in the text of 2024, moved in July 2026", P.dim, ha="left")
    save(fig, "gov_dates", P)


def draw_four_functions(P):
    """Govern carries the other three, which follow each other in a loop."""
    fig, ax = canvas(26)
    for x, colour, name, line in [(1, P.c1, "Map", "What is it for,\nwhom can it harm?"),
                                  (24, P.c2, "Measure", "Test it: errors,\nbias, attacks"),
                                  (47, P.c3, "Manage", "Decide, repair,\nwatch, switch off")]:
        box(ax, P, x, 1, 18, 11, colour, 0.16, 1.7)
        put(ax, x + 9, 3.6, name, ink(P, colour), 12.5, True)
        put(ax, x + 9, 8, line, P.text)
    arrow(ax, P.dim, (19.4, 6.5), (23.6, 6.5))
    arrow(ax, P.dim, (42.4, 6.5), (46.6, 6.5))
    ax.plot([56, 56, 10, 10], [12, 14.6, 14.6, 13.4], color=P.dim, linewidth=1.6)
    arrow(ax, P.dim, (10, 14.6), (10, 12.2), 1.6)
    put(ax, 33, 16.2, "and again after each change", P.dim)
    box(ax, P, 1, 18.4, 64, 6.6, P.c4, 0.18, 1.7)
    put(ax, 33, 20.5, "Govern", P.warn, 12.5, True)
    put(ax, 33, 23.1, "Policy, roles, inventory, training: carries the other three", P.text)
    save(fig, "gov_four_functions", P)


def draw_evidence(P):
    """One requirement, one control, and two halves of the evidence."""
    fig, ax = canvas(30)
    for x, w, colour, head, line in [(0.8, 19, P.c3, "Requirement", "Resist attacks"),
                                     (24.4, 17.4, P.c1, "Control", "Red teaming before\neach release")]:
        box(ax, P, x, 9.5, w, 10, colour, 0.15, 1.6)
        put(ax, x + w / 2, 12, head, ink(P, colour), 11.5, True)
        put(ax, x + w / 2, 16, line, P.text)
    arrow(ax, P.dim, (20.3, 14.5), (24, 14.5))
    ax.plot([41.8, 43.6], [14.5, 14.5], color=P.dim, linewidth=1.8)
    ax.plot([43.6, 43.6], [7.5, 22], color=P.dim, linewidth=1.8)
    for y, colour, head, line in [(1.4, P.c2, "Evidence from a product", "Report: which attacks\ngot through"),
                                  (16.4, P.good, "Evidence from people", "Who repaired it,\nand who signed")]:
        box(ax, P, 47, y, 18.2, 12.2, colour, 0.15, 1.6)
        put(ax, 56.1, y + 2.9, head.replace(" from ", "\nfrom "), ink(P, colour), 10.5, True)
        put(ax, 56.1, y + 8.2, line, P.text, 10)
        arrow(ax, P.dim, (43.6, y + 6.1), (46.7, y + 6.1))
    save(fig, "gov_evidence", P)


def draw_inventory(P):
    """An application, its model, the data behind it, its agent and tool server."""
    fig, ax = canvas(33)
    nodes = {"app": (1, 10, 16, P.c1, "Application", "alert desk"),
             "agent": (25, 10, 16, P.c3, "Agent", "sorts alerts"),
             "model": (49, 1, 16, P.c2, "Model", "name, version"),
             "tool": (49, 19, 16, P.c4, "Tool server", "firewall, users"),
             "data": (25, 25.4, 16, P.dim, "Data set", "old alerts")}
    for x, y, w, colour, name, line in nodes.values():
        box(ax, P, x, y, w, 6.6, colour, 0.16, 1.7)
        put(ax, x + w / 2, y + 2.2, name, ink(P, colour), 11.5, True)
        put(ax, x + w / 2, y + 4.7, line, P.text)
    arrow(ax, P.dim, (17.4, 13.3), (24.6, 13.3))
    put(ax, 21, 11.7, "uses", P.dim, 10)
    arrow(ax, P.dim, (41.4, 11.6), (48.6, 5.6))
    put(ax, 42.6, 7.2, "asks", P.dim, 10)
    arrow(ax, P.dim, (41.4, 15), (48.6, 21))
    put(ax, 43, 19.8, "calls", P.dim, 10)
    arrow(ax, P.dim, (33, 25), (33, 17))
    put(ax, 34.2, 21.2, "examples", P.dim, 10, ha="left")
    put(ax, 1, 22.4, "For each entry:\nowner, purpose,\nversion, data", P.text, 10.5, True, ha="left", va="top")
    save(fig, "gov_inventory", P)


def draw_visible(P):
    """What discovery can see above the line, what only a question reveals below it."""
    fig, ax = canvas(32)
    ax.add_patch(Polygon([(12, 14.6), (54, 14.6), (48, 3.4), (37, 0.6), (27, 1.8), (17, 5)], closed=True,
                         facecolor=P.soft(P.good, 0.24), edgecolor=P.good, linewidth=1.6))
    ax.add_patch(Polygon([(8, 14.6), (58, 14.6), (52, 27), (33, 31.4), (13, 26)], closed=True,
                         facecolor=P.soft(P.c1, 0.16), edgecolor=P.c1, linewidth=1.6))
    ax.plot([0.5, 65.5], [14.6, 14.6], color=P.info, linewidth=2.4)
    put(ax, 33, 5.6, "AI tools on company devices", P.text)
    put(ax, 33, 8.6, "Agents on connected", P.text)
    put(ax, 33, 11, "platforms, MCP servers", P.text)
    put(ax, 33, 18.4, "AI that came with an update of bought software", P.text)
    put(ax, 33, 21.6, "Models inside your own programs", P.text)
    put(ax, 33, 24.8, "Training data, purpose, owner", P.text)
    put(ax, 65.3, 12.6, "discovery", P.good, 11, True, ha="right")
    put(ax, 65.3, 16.8, "ask", P.s1, 11, True, ha="right")
    save(fig, "gov_visible", P)


if __name__ == "__main__":
    for P in each_look():
        for draw in (draw_force_and_detail, draw_four_steps, draw_dates, draw_four_functions,
                     draw_evidence, draw_inventory, draw_visible):
            draw(P)
    print("gov_*.png written")
