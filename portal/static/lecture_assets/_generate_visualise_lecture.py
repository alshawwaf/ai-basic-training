"""
Generate matplotlib PNGs for the "Visualising Your Data" lecture
(curriculum/stage1_classic_ml/01_what_is_ml/2_coding_exercises/4_visualise/lecture.md).

Re-run this any time you want to regenerate the visuals:
    python portal/static/lecture_assets/_generate_visualise_lecture.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
The digits keep the meaning of cmap="gray_r" (high value = dark ink) in both
looks, because that is what the lecture explains; the paper under the ink is
quieter in the dark look.
"""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.datasets import load_digits

from _look import each_look, save

digits = load_digits()

# Pick one obvious sample per digit class
sample_3 = digits.images[digits.target == 3][0]
sample_5 = digits.images[digits.target == 5][0]
sample_8 = digits.images[digits.target == 8][0]


def paper_cmap(P):
    """Like cmap="gray_r" (high value = dark ink), on a paper that fits the look."""
    if P.dark:
        return LinearSegmentedColormap.from_list("paper", [P.soft(P.text, 0.74), P.page])
    return P.cmap_ink


def picture(ax, P, img, cmap=None, frame=True):
    """imshow without ticks; the frame keeps the paper apart from the page."""
    ax.imshow(img, cmap=cmap or paper_cmap(P))
    ax.grid(False)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(frame)


def default_panel(ax, P, img):
    """A panel as matplotlib draws it by default: border and rulers visible."""
    ax.imshow(img, cmap=paper_cmap(P))
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_edgecolor(P.dim)


# ── 0. ax-vs-axes bridge example output ────────────────────────────────────
# Exactly the script that appears in the lecture's "ax vs axes" bridge box,
# so the reader sees the output of the code they just read.
def draw_ax_vs_axes(P):
    fig, axes = plt.subplots(1, 3, figsize=(6, 2.3))
    for k in range(3):
        default_panel(axes[k], P, digits.images[k])
    fig.suptitle("First three digits", fontsize=13)
    save(fig, "ax_vs_axes_example", P)


# ── 1. plt.subplots(): empty 2x3 grid with axes[r][c] labels ───────────────
def draw_grid(P):
    fig, axes = plt.subplots(2, 3, figsize=(6.6, 3.2), gridspec_kw=dict(wspace=0.12, hspace=0.16))
    for r in range(2):
        for c in range(3):
            ax = axes[r][c]
            ax.set_facecolor(P.soft(P.c2, 0.08))
            ax.text(0.5, 0.5, f"axes[{r}][{c}]", ha="center", va="center",
                    family="monospace", fontsize=15, color=P.info, fontweight="bold")
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(True)
                spine.set_edgecolor(P.c2)
                spine.set_linewidth(1.5)
    save(fig, "subplots_grid", P)


# ── 2. ax.imshow(): numbers on the left, rendered image on the right ───────
def draw_imshow(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.3), gridspec_kw=dict(wspace=0.32))
    ax = axes[0]
    ax.set_xlim(-0.5, 7.5)
    ax.set_ylim(7.5, -0.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor(P.soft(P.c2, 0.06))
    for spine in ax.spines.values():
        spine.set_visible(True)
    for i in range(8):
        for j in range(8):
            v = int(sample_3[i, j])
            ax.text(j, i, v, ha="center", va="center", fontsize=11,
                    color=P.info if v else P.faint)
    ax.set_title("the 8x8 array")
    picture(axes[1], P, sample_3)
    axes[1].set_title('cmap="gray_r"', family="monospace")
    fig.canvas.draw()
    left, right = (a.get_position() for a in axes)
    fig.text((left.x1 + right.x0) / 2, (left.y0 + left.y1) / 2, "→",
             ha="center", va="center", fontsize=24, color=P.dim)
    save(fig, "imshow_demo", P)


# ── 3. cmap comparison: same digit, four colourmaps ────────────────────────
# "hot" and "viridis" keep their real colours: they are the subject here.
def draw_cmaps(P):
    fig, axes = plt.subplots(1, 4, figsize=(6.6, 2.1), gridspec_kw=dict(wspace=0.1))
    paper = paper_cmap(P)
    for ax, (name, cmap) in zip(axes, [("gray_r", paper), ("gray", paper.reversed()),
                                       ("hot", "hot"), ("viridis", "viridis")]):
        picture(ax, P, sample_3, cmap=cmap)
        ax.set_title(f'"{name}"', family="monospace", pad=7)
    save(fig, "cmap_compare", P)


# ── 4. axis on vs axis off ─────────────────────────────────────────────────
def draw_axis(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.3), gridspec_kw=dict(wspace=0.2))
    default_panel(axes[0], P, sample_3)
    axes[0].set_title("default: rulers visible")
    axes[1].imshow(sample_3, cmap=paper_cmap(P))
    axes[1].set_title('ax.axis("off")', family="monospace")
    axes[1].axis("off")
    save(fig, "axis_on_off", P)


# ── 5. fig.suptitle(): three panels with one heading above ─────────────────
def draw_suptitle(P):
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.9))
    for ax, img, label in zip(axes, [sample_3, sample_5, sample_8], ["3", "5", "8"]):
        picture(ax, P, img)
        ax.set_title(label, fontsize=13)
    fig.suptitle('fig.suptitle("Sample digits per class")', fontsize=13,
                 family="monospace", fontweight="bold", color=P.info)
    fig.tight_layout()
    save(fig, "suptitle_demo", P)


# ── 6. tight_layout(): collision vs cleaned up ─────────────────────────────
# The two pictures stand side by side in the page, each at half the width.
def draw_collision(P, use_tight, stem):
    fig, axes = plt.subplots(2, 3, figsize=(4.6, 2.9))
    for ax, img in zip(axes.flat, [sample_3, sample_5, sample_8] * 2):
        picture(ax, P, img)
        ax.set_title("a panel title", fontsize=12, fontweight="normal", pad=9)
    fig.suptitle("with tight_layout()" if use_tight else "default: titles collide",
                 fontsize=13, fontweight="bold", color=P.good if use_tight else P.bad)
    if use_tight:
        fig.tight_layout()
    save(fig, stem, P, bbox_inches=None)


# ── 7. Average image per digit class ───────────────────────────────────────
def draw_averages(P):
    fig, axes = plt.subplots(1, 10, figsize=(6.6, 1.05), gridspec_kw=dict(wspace=0.08))
    for d, ax in enumerate(axes):
        picture(ax, P, digits.images[digits.target == d].mean(axis=0))
        ax.set_title(str(d), fontsize=13, pad=5)
    save(fig, "average_digits_per_class", P)


# ── 8. plt.show() vs plt.savefig(): pure I/O, no useful visual ─────────────

for P in each_look():
    draw_ax_vs_axes(P)
    draw_grid(P)
    draw_imshow(P)
    draw_cmaps(P)
    draw_axis(P)
    draw_suptitle(P)
    draw_collision(P, False, "tight_layout_off")
    draw_collision(P, True, "tight_layout_on")
    draw_averages(P)

print("Wrote 9 visualise-lecture images in both looks")
