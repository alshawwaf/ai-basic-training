"""
Generate visuals for the Loading a Dataset lecture.
    python portal/static/lecture_assets/_generate_loading_data.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from sklearn.datasets import load_digits

from _look import each_look, save

digits = load_digits()
sample_0 = digits.images[0]            # the very first sample (a 0)


def paper_cmap(P):
    """Like cmap="gray_r" (high value = dark ink), on a paper that fits the look."""
    if P.dark:
        return LinearSegmentedColormap.from_list("paper", [P.soft(P.text, 0.74), P.page])
    return P.cmap_ink


def number_grid(ax, P, values):
    """The 8x8 numbers in a quiet grid."""
    ax.set_xlim(-0.5, 7.5)
    ax.set_ylim(7.5, -0.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor(P.soft(P.c2, 0.06))
    for i in range(8):
        for j in range(8):
            v = int(values[i, j])
            ax.text(j, i, v, ha="center", va="center", fontsize=11,
                    color=P.info if v else P.faint)
    for spine in ax.spines.values():
        spine.set_visible(True)


# ── 1. Real digit + its underlying numbers ─────────────────────────────────
def draw_sample(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.3), gridspec_kw=dict(wspace=0.32))
    number_grid(axes[0], P, sample_0)
    axes[0].set_title("8x8 numbers")
    axes[1].imshow(sample_0, cmap=paper_cmap(P))
    axes[1].set_title("the same, as pixels")
    axes[1].set_xticks([])
    axes[1].set_yticks([])
    axes[1].grid(False)
    for spine in axes[1].spines.values():
        spine.set_visible(True)
    fig.canvas.draw()
    left, right = (ax.get_position() for ax in axes)
    fig.text((left.x1 + right.x0) / 2, (left.y0 + left.y1) / 2, "→",
             ha="center", va="center", fontsize=24, color=P.dim)
    save(fig, "loading_digit_sample", P)


# ── 2. Bunch object structure ──────────────────────────────────────────────
def draw_bunch(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_xlim(0, 6.6)
    ax.set_ylim(0, 3.3)
    ax.axis("off")
    shape = "round,pad=0,rounding_size=0.09"
    ax.add_patch(FancyBboxPatch((2.2, 2.65), 2.2, 0.55, boxstyle=shape,
                                facecolor=P.soft(P.c1, 0.18), edgecolor=P.c1, linewidth=1.5))
    ax.text(3.3, 2.925, "load_digits()", ha="center", va="center",
            fontsize=13, family="monospace", fontweight="bold")
    fields = [
        (".data", "ndarray", "(1797, 64)", "feed to the\nmodel"),
        (".target", "ndarray", "(1797,)", "the answers\n(0-9)"),
        (".images", "ndarray", "(1797, 8, 8)", "for plotting"),
        (".DESCR", "str", "", "human\ndescription"),
    ]
    for k, (name, kind, dims, role) in enumerate(fields):
        x, w = 0.05 + k * 1.65, 1.52
        ax.add_patch(FancyBboxPatch((x, 0.1), w, 1.85, boxstyle=shape,
                                    facecolor=P.soft(P.c2, 0.08), edgecolor=P.c2, linewidth=1.3))
        ax.text(x + w / 2, 1.68, name, ha="center", va="center", fontsize=12.5,
                color=P.info, family="monospace", fontweight="bold")
        ax.text(x + w / 2, 1.17, kind + ("\n" + dims if dims else ""),
                ha="center", va="center", fontsize=10.5, linespacing=1.35)
        ax.text(x + w / 2, 0.46, role, ha="center", va="center",
                fontsize=10.5, color=P.dim, linespacing=1.3)
        ax.add_patch(FancyArrowPatch((3.3, 2.65), (x + w / 2, 1.97), arrowstyle="-|>",
                                     mutation_scale=11, color=P.dim, linewidth=1.2,
                                     shrinkA=0, shrinkB=0))
    save(fig, "loading_bunch_structure", P)


# ── 3. DataFrame preview as a styled table ─────────────────────────────────
def draw_dataframe(P):
    df = pd.DataFrame(digits.data[:6], columns=[f"pixel_{i}" for i in range(64)])
    df["target"] = digits.target[:6]
    cols = ["pixel_0", "pixel_1", "pixel_21", "pixel_32", "pixel_43", "pixel_63", "target"]
    preview = df[cols].astype(int)

    fig, ax = plt.subplots(figsize=(6.6, 2.5))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.axis("off")
    table = ax.table(cellText=preview.values, colLabels=cols, cellLoc="center",
                     bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor(P.line_strong)
        cell.set_linewidth(0.8)
        cell.set_facecolor("none")
        cell.set_text_props(color=P.text)
        if c == len(cols) - 1:
            cell.set_facecolor(P.soft(P.c4, 0.34))
            cell.set_text_props(weight="bold")
        if r == 0:
            cell.set_facecolor(P.soft(P.c4, 0.50) if c == len(cols) - 1 else P.soft(P.c2, 0.28))
            cell.set_text_props(weight="bold")
    save(fig, "loading_dataframe_preview", P)


# ── 4. Boolean mask filter ─────────────────────────────────────────────────
def draw_mask(P):
    example = np.array([5, 3, 7, 3, 1, 8, 3, 0])
    mask = example == 3
    fig, ax = plt.subplots(figsize=(6.6, 3.9))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_xlim(0, 6.6)
    ax.set_ylim(0, 3.9)
    ax.axis("off")
    step, high, top = 0.41, 0.35, 3.02

    def cell(x, row, w, label, fill, edge, colour, bold=False):
        y = top - row * step
        ax.add_patch(plt.Rectangle((x, y), w, high, facecolor=fill, edgecolor=edge, linewidth=1.1))
        ax.text(x + w / 2, y + high / 2 - 0.01, label, ha="center", va="center", fontsize=12,
                color=colour, fontweight="bold" if bold else "normal")

    for x, title in [(0.95, 'df["target"]'), (3.3, "== 3"), (5.65, "df[mask]")]:
        ax.text(x, 3.68, title, ha="center", va="center", fontsize=13,
                family="monospace", fontweight="bold")
    for x in (2.05, 4.55):
        ax.text(x, top - 3.5 * step + high / 2, "→", ha="center", va="center",
                fontsize=22, color=P.dim)
    kept = 0
    for i, (t, m) in enumerate(zip(example, mask)):
        cell(0.4, i, 1.1, str(t), P.soft(P.dim, 0.06), P.line_strong, P.text)
        tone = P.good if m else P.bad
        cell(2.6, i, 1.4, "True" if m else "False", P.soft(tone, 0.20 if m else 0.10),
             tone, tone, bold=bool(m))
        if m:
            cell(5.1, kept, 1.1, str(t), P.soft(P.good, 0.20), P.good, P.text, bold=True)
            kept += 1
    ax.text(5.65, top - kept * step + 0.14, f"{kept} rows kept", ha="center", va="center",
            fontsize=11.5, color=P.good, fontweight="bold")
    save(fig, "loading_mask_filter", P)


for P in each_look():
    draw_sample(P)
    draw_bunch(P)
    draw_dataframe(P)
    draw_mask(P)

print("Wrote 4 loading-data images in both looks")
