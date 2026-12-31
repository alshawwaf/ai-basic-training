"""
Generate the pictures of the lecture "Identity and Access for Agents" (lesson AI Agent
Security + MCP), each one twice: "x.png" for the light look and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_s5_02_identity.py

agid_two_tokens.png   a borrowed token against a token that names person and agent
agid_mcp_login.png    how a client gets a token for one remote MCP server
                      (specification 2026-07-28, simplified)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from _look import each_look, save

MONO = "DejaVu Sans Mono"


def canvas(height):
    """One unit is a tenth of an inch: x from 0 to 66, y from 0 at the top."""
    fig = plt.figure(figsize=(6.6, height / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 66)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def put(ax, x, y, text, colour, size=10.5, bold=False, ha="center", mono=False):
    extra = {"family": MONO} if mono else {}
    ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va="center", zorder=6,
            fontweight="bold" if bold else "normal", linespacing=1.3, **extra)


def box(ax, P, x, y, w, h, colour, fill=0.12, lw=1.4, r=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=lw, zorder=3))


def arrow(ax, colour, start, end, lw=1.8):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13, color=colour,
                                 linewidth=lw, shrinkA=0, shrinkB=0, zorder=2))


def key(ax, P, x, y, colour, teeth):
    """A key: a ring and a shaft, one tooth for each right."""
    ax.add_patch(Circle((x, y), 1.7, facecolor=P.soft(colour, 0.25), edgecolor=colour, linewidth=2.4, zorder=5))
    end = x + 3.6 + teeth * 1.4
    ax.plot([x + 1.7, end], [y, y], color=colour, linewidth=2.8, solid_capstyle="round", zorder=5)
    for i in range(teeth):
        tx = end - i * 1.4
        ax.plot([tx, tx], [y, y + 1.4], color=colour, linewidth=2.6, solid_capstyle="round", zorder=5)


def draw_two_tokens(P):
    fig, ax = canvas(37)
    for top, title, colour, teeth, names, log, verdict in [
            (0, "Borrowed token", P.bad, 8, "the token names admin-07", "admin-07", "Who was it?"),
            (19.5, "Delegation", P.good, 2, "the token names both", "soc-helper\nfor admin-07", "Both are named")]:
        put(ax, 0.8, top + 1.6, title, colour, 12, bold=True, ha="left")
        box(ax, P, 0.8, top + 4.2, 13, 9.4, P.dim, 0.08)
        put(ax, 7.3, top + 7.4, "Person", P.text, 11, bold=True)
        put(ax, 7.3, top + 10.4, "admin-07", P.dim)
        arrow(ax, P.dim, (13.8, top + 8.9), (18.4, top + 8.9))
        box(ax, P, 18.4, top + 4.2, 23, 9.4, colour, 0.12)
        put(ax, 20, top + 6.6, "Agent", P.text, 11, bold=True, ha="left")
        put(ax, 40, top + 6.6, f"{teeth} rights", colour, 11, bold=True, ha="right")
        key(ax, P, 22.2, top + 10.3, colour, teeth)
        arrow(ax, P.dim, (41.4, top + 8.9), (46, top + 8.9))
        box(ax, P, 46, top + 4.2, 19.2, 9.4, P.dim, 0.08)
        put(ax, 55.6, top + 6.3, "The log says", P.dim)
        put(ax, 55.6, top + 10.3, log, P.text, 10.5, bold=True, mono=True)
        put(ax, 55.6, top + 15.6, verdict, colour, 11, bold=True)
        put(ax, 29.9, top + 15.6, names, P.dim)
    ax.plot([0.8, 65.2], [18.1, 18.1], color=P.line, linewidth=1)
    save(fig, "agid_two_tokens", P)


def draw_mcp_login(P):
    fig, ax = canvas(32)

    def number(x, y, n):
        ax.add_patch(Circle((x, y), 1.45, facecolor=P.s1, edgecolor="none", zorder=5))
        put(ax, x, y + 0.05, str(n), P.card, 10.5, bold=True)

    for x, y, w, name, colour in ((0.8, 0.8, 14, "Login\nservice", P.c4), (0.8, 20, 14, "Client", P.c1),
                                  (31, 20, 13, "MCP\nserver", P.c2), (56, 20, 9.2, "System\nbehind", P.dim)):
        box(ax, P, x, y, w, 8.6, colour, 0.14)
        put(ax, x + w / 2, y + 4.3, name, P.text, 11, bold=True)
    arrow(ax, P.dim, (14.8, 22), (31, 22))                       # 1: a call without a token
    number(17, 19, 1)
    put(ax, 19.2, 19, "no token: 401", P.dim, ha="left")
    arrow(ax, P.dim, (5, 20), (5, 9.4))                          # 2: a token for this server
    arrow(ax, P.good, (10.6, 9.4), (10.6, 20), lw=2.4)
    number(14, 13.2, 2)
    put(ax, 16.2, 13.2, "token A, only for this server", P.good, bold=True, ha="left")
    arrow(ax, P.good, (14.8, 26.4), (31, 26.4), lw=2.4)          # 3: the call with A
    number(17, 29.6, 3)
    put(ax, 19.2, 29.6, "call with A", P.good, bold=True, ha="left")
    arrow(ax, P.good, (44, 26.4), (56, 26.4), lw=2.4)            # 4: another token
    number(46, 29.6, 4)
    put(ax, 48.2, 29.6, "call with B", P.good, bold=True, ha="left")
    arrow(ax, P.bad, (44, 22), (56, 22))
    ax.plot([48.6, 50.8, None, 48.6, 50.8], [20.9, 23.1, None, 23.1, 20.9], color=P.bad, linewidth=3,
            solid_capstyle="round", zorder=6)
    put(ax, 50, 18.4, "never pass A on", P.bad, bold=True)
    save(fig, "agid_mcp_login", P)


if __name__ == "__main__":
    for look in each_look():
        draw_two_tokens(look)
        draw_mcp_login(look)
