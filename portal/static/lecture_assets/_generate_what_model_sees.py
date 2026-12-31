"""
Generate visuals for the What the Model Actually Sees lecture.
    python portal/static/lecture_assets/_generate_what_model_sees.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits

from _look import each_look, save

digits = load_digits()
sample = digits.images[0]   # a 0

df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
with np.errstate(invalid="ignore", divide="ignore"):
    corr_values = df.drop(columns=["target"]).corrwith(df["target"]).abs().values
corr_values = np.nan_to_num(corr_values, nan=0.0)  # zero-variance pixels -> 0
corr_grid = corr_values.reshape(8, 8)


def frame(ax, P):
    ax.grid(False)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(True)


def grid_8x8(ax, P):
    ax.set_xlim(-0.5, 7.5)
    ax.set_ylim(7.5, -0.5)
    ax.set_aspect("equal")
    ax.set_facecolor(P.soft(P.c2, 0.06))


# ── 1. Human view -> model view -> flat vector ────────────────────────────
def draw_pipeline(P):
    fig = plt.figure(figsize=(6.6, 4.9))
    ax = fig.add_axes([0.02, 0.40, 0.44, 0.53])
    ax.imshow(sample, cmap=P.cmap_ink)
    frame(ax, P)
    ax.set_title("1. What you see")

    ax = fig.add_axes([0.54, 0.40, 0.44, 0.53])
    grid_8x8(ax, P)
    frame(ax, P)
    for i in range(8):
        for j in range(8):
            v = int(sample[i, j])
            ax.text(j, i, v, ha="center", va="center", fontsize=11,
                    color=P.info if v else P.faint)
    ax.set_title("2. The 8x8 array")

    # the flat row: all 64 cells as a strip, its two ends as readable numbers
    flat = sample.flatten().astype(int)
    ax = fig.add_axes([0.02, 0.195, 0.96, 0.055])
    ax.imshow(flat.reshape(1, 64), cmap=P.cmap_ink, aspect="auto")
    frame(ax, P)
    ax.set_title("3. What the model receives: one flat row of 64 numbers", color=P.c1)

    ax = fig.add_axes([0.02, 0.055, 0.96, 0.085])
    cells = [str(v) for v in flat[:9]] + ["…"] + [str(v) for v in flat[-7:]]
    n = len(cells)
    ax.set_xlim(-0.5, n - 0.5)
    ax.set_ylim(-0.5, 0.5)
    frame(ax, P)
    ax.set_facecolor(P.soft(P.c1, 0.10))
    for k, v in enumerate(cells):
        ax.text(k, -0.03, v, ha="center", va="center", fontsize=12.5, fontweight="bold")
    ax.text(0, -0.75, "pixel_0", ha="left", va="top", fontsize=10.5, color=P.dim,
            transform=ax.transData)
    ax.texts[-1].set_x(-0.5)
    ax.text(n - 0.5, -0.75, "pixel_63", ha="right", va="top", fontsize=10.5, color=P.dim)
    save(fig, "model_sees_pipeline", P)


# ── 2. Correlation heatmap on the 8x8 grid ────────────────────────────────
def draw_correlation(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.75),
                             gridspec_kw=dict(width_ratios=[1.45, 1], wspace=0.1))
    ax = axes[0]
    ax.imshow(corr_grid, cmap=P.cmap(), vmin=0, vmax=corr_values.max())
    ax.grid(False)
    ax.set_xticks(range(8))
    ax.set_yticks(range(8))
    ax.tick_params(length=0)
    ax.set_title("|correlation| with label")
    for i in range(8):
        for j in range(8):
            v = corr_grid[i, j]
            strong = v > 0.72 * corr_values.max()
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=10,
                    color=P.card if strong else P.text,
                    fontweight="bold" if strong else "normal")

    # Right: the 3 pixels with the highest correlation on a real digit
    ax = axes[1]
    ax.imshow(digits.images[digits.target == 3][0], cmap=P.cmap_ink)
    frame(ax, P)
    for idx in np.argsort(corr_values)[::-1][:3]:
        r, c = idx // 8, idx % 8
        ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fill=False,
                                   edgecolor=P.c2, linewidth=3))
        ax.text(c - 0.75, r, str(idx), ha="right", va="center", fontsize=11,
                color=P.info, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", facecolor=P.card, edgecolor=P.c2, linewidth=1))
    ax.set_title("top 3 on a real 3")
    save(fig, "model_sees_correlation", P)


# ── 3. Pixel index -> row, col mapping ────────────────────────────────────
def draw_index(P):
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    grid_8x8(ax, P)
    r, c = 52 // 8, 52 % 8
    ax.axhspan(r - 0.5, r + 0.5, color=P.soft(P.dim, 0.14), zorder=0)
    ax.axvspan(c - 0.5, c + 0.5, color=P.soft(P.dim, 0.14), zorder=0)
    for idx in range(64):
        hit = idx == 52
        ax.text(idx % 8, idx // 8, str(idx), ha="center", va="center",
                fontsize=14 if hit else 12.5, color=P.seal if hit else P.info,
                fontweight="bold" if hit else "normal")
    ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fill=False,
                               edgecolor=P.seal, linewidth=3, zorder=4))
    ax.set_xticks(range(8))
    ax.set_yticks(range(8))
    ax.tick_params(length=0, labelsize=11.5)
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(True)
    ax.set_xlabel("col = i % 8", family="monospace", fontsize=12)
    ax.set_ylabel("row = i // 8", family="monospace", fontsize=12)
    save(fig, "model_sees_index_grid", P)


# ── 4. Security-equivalent comparison ─────────────────────────────────────
def draw_parallel(P):
    fig, axes = plt.subplots(2, 1, figsize=(6.6, 3.0), gridspec_kw=dict(hspace=0.95))

    def row(ax, values, names, title, label, tone, widths=None):
        edges = np.concatenate([[0], np.cumsum(widths or [1] * len(values))])
        ax.set_xlim(0, edges[-1])
        ax.set_ylim(-0.5, 0.5)
        frame(ax, P)
        ax.set_facecolor(P.soft(P.c2, 0.08))
        for k, v in enumerate(values):
            x = (edges[k] + edges[k + 1]) / 2
            ax.text(x, 0.17 if names else -0.02, v, ha="center", va="center",
                    fontsize=11.5, color=P.info, fontweight="bold")
            if names:
                ax.text(x, -0.24, names[k], ha="center", va="center", fontsize=10.5, color=P.dim)
            if k:
                ax.axvline(edges[k], color=P.line, linewidth=0.9)
        ax.set_title(title, loc="left", fontsize=11.5, pad=7)
        ax.set_title("label = " + label, loc="right", fontsize=11.5, color=tone, pad=7)

    row(axes[0], [str(v) for v in sample.flatten().astype(int)[:10]], None,
        "Digit: first 10 of 64 pixels", "0", P.c1)
    row(axes[1], ["1048576", "443", "2.4", "1024", "0", "3", "1", "0.87", "1024"],
        ["bytes", "port", "secs", "pkts", "rst", "syn", "fin", "entropy", "size"],
        "Security: 9 connection features", "malicious", P.bad,
        widths=[1.55, 0.95, 0.95, 1.05, 0.8, 0.8, 0.8, 1.2, 1.05])
    save(fig, "model_sees_security_parallel", P)


for P in each_look():
    draw_pipeline(P)
    draw_correlation(P)
    draw_index(P)
    draw_parallel(P)

print("Wrote 4 what-model-sees images in both looks")
