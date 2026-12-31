"""
Generate the two pictures that explain a vector database step by step:
    gn_vector_db_index.png     INDEX phase: documents become points
    gn_vector_db_search.png    SEARCH phase: the query lands, find the K nearest
Each one is written twice: "x.png" for the light look of the site and
"x.dark.png" for the dark look (colours and saving: _look.py).

This is a *teaching diagram*, not a benchmark. The 2D positions are
hand-crafted so the clusters are unambiguous and labels do not collide.
No sentence-transformers / torch dependency.

Run:
    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_vector_db.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from _look import each_look, save

# ── Hand-crafted "embedding" coordinates ──────────────────────────────
# Each entry: (text, group, x, y, side of the dot where the label stands)
# Positions and sides are tuned by hand so nothing overlaps.
docs = [
    # threat cluster (wider spread, biased to the left half)
    ("Ransomware encrypted\nthe file server",   "threat",  -3.4,  2.2, "below"),
    ("Phishing email\nimpersonating IT",        "threat",  -3.2,  0.9, "below"),
    ("SQL injection\nin login form",            "threat",  -3.6, -0.4, "below"),
    ("Suspicious\nPowerShell process",          "threat",  -2.0,  2.6, "right"),
    ("Credential dump\non a leak site",         "threat",  -1.6,  1.3, "right"),

    # network cluster (right half, upper)
    ("Firewall rule\nallows port 443",          "network",  3.0,  2.4, "right"),
    ("Router BGP session\nreconverged",         "network",  2.9,  1.3, "right"),
    ("VPN tunnel\nrenegotiated keys",           "network",  2.4,  0.4, "right"),
    ("Switch spanning-\ntree change",           "network",  3.1, -0.7, "right"),

    # unrelated cluster (lower middle)
    ("Recipe for\nchocolate cake",              "other",   -1.2, -2.6, "left"),
    ("Football match\nresults",                 "other",    1.0, -2.9, "right"),
    ("Coffee shop\nopening hours",              "other",    0.0, -1.9, "right"),
]
groups = [d[1] for d in docs]
V2 = np.array([[d[2], d[3]] for d in docs], dtype=float)

# The query lands among the threat documents, a little off their middle.
query_text = "How do I detect\nransomware on a host?"
q2 = np.array([-2.6, 1.7])

# Top-3 nearest by Euclidean distance
dists = np.linalg.norm(V2 - q2, axis=1)
topk_idx = np.argsort(dists)[:3]

GROUP_LABEL = {"threat": "threat docs", "network": "network docs", "other": "other docs"}
MARKER = {"threat": "o", "network": "s", "other": "D"}
XLIM, YLIM = (-5.6, 5.9), (-3.6, 3.4)
SIDES = {"right": (11, 0, "left", "center"), "left": (-11, 0, "right", "center"),
         "below": (0, -10, "center", "top")}


def colours(P):
    return {"threat": P.bad, "network": P.c2, "other": P.dim}


def empty_map(P):
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    ax.set_xlabel("embedding dim 1 (illustrative)")
    ax.set_ylabel("embedding dim 2 (illustrative)")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    return fig, ax


def dots(ax, P, size, alpha):
    for grp, colour in colours(P).items():
        mask = [g == grp for g in groups]
        ax.scatter(V2[mask, 0], V2[mask, 1], s=size * (0.8 if grp == "other" else 1), color=colour,
                   marker=MARKER[grp], edgecolor=P.card, linewidth=1.4, zorder=3, alpha=alpha,
                   label=GROUP_LABEL[grp])


def legend_above(ax):
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, fontsize=11,
              handletextpad=0.2, columnspacing=1.6)


def draw_index(P):
    """STEP 1: every document becomes a point."""
    fig, ax = empty_map(P)
    dots(ax, P, 130, 1.0)
    for (text, _, x, y, side) in docs:
        dx, dy, ha, va = SIDES[side]
        ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points",
                    fontsize=10, color=P.text, ha=ha, va=va, linespacing=1.15)
    legend_above(ax)
    save(fig, "gn_vector_db_index", P)


def draw_search(P):
    """STEP 2: the query lands, the three nearest documents come back."""
    fig, ax = empty_map(P)
    dots(ax, P, 90, 0.40)
    place = [(-8, 19, "center"), (0, -19, "center"), (17, 0, "left")]     # labels #1, #2, #3
    for rank, idx in enumerate(topk_idx):
        x, y = V2[idx]
        ax.annotate("", xy=(x, y), xytext=tuple(q2),
                    arrowprops=dict(arrowstyle="-|>", color=P.c4, lw=2.4, shrinkA=9, shrinkB=12),
                    zorder=4)
        ax.scatter([x], [y], s=400, facecolors="none", edgecolor=P.c4, linewidth=3, zorder=5)
        ax.scatter([x], [y], s=130, color=colours(P)[groups[idx]], marker=MARKER[groups[idx]],
                   edgecolor=P.card, linewidth=1.4, zorder=6)
        dx, dy, ha = place[rank]
        ax.annotate(f"#{rank + 1}  d = {dists[idx]:.2f}", (x, y), xytext=(dx, dy),
                    textcoords="offset points", fontsize=11, color=P.text, fontweight="bold",
                    ha=ha, va="center")
    ax.scatter([q2[0]], [q2[1]], s=430, marker="*", color=P.c1, edgecolor=P.card, linewidth=1.4,
               zorder=7, label="query")
    # the text of the query stands well below the cluster, away from the rings
    ax.annotate(f'query:\n"{query_text}"', tuple(q2), xytext=(-2.2, -0.85), textcoords="data",
                fontsize=11, color=P.s1, fontweight="bold", ha="left", va="center",
                bbox=dict(boxstyle="round,pad=0.45", facecolor=P.soft(P.c1, 0.10),
                          edgecolor=P.c1, lw=1.4),
                arrowprops=dict(arrowstyle="-|>", color=P.c1, lw=1.6, shrinkA=3, shrinkB=11,
                                connectionstyle="arc3,rad=-0.15"))
    legend_above(ax)
    save(fig, "gn_vector_db_search", P)


for P in each_look():
    draw_index(P)
    draw_search(P)
    print(f"  wrote gn_vector_db_index and gn_vector_db_search, {P.look} look")
