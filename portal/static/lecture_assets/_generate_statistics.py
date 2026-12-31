"""
Generate visuals for the Shape, Statistics, and Missing Values lecture.
    python portal/static/lecture_assets/_generate_statistics.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sklearn.datasets import load_digits

from _look import each_look, save

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
desc = df[["pixel_0", "pixel_10", "pixel_36", "pixel_63", "target"]].describe().round(2)
stds = df.drop(columns=["target"]).std().values
mean_img = digits.images.mean(axis=0)


# ── 1. .describe() output as a real styled table ───────────────────────────
def draw_describe(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.axis("off")
    rows = [[name] + [f"{v:.2f}" for v in row] for name, row in zip(desc.index, desc.values)]
    table = ax.table(cellText=rows, colLabels=[""] + list(desc.columns), cellLoc="center",
                     bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    std_row = list(desc.index).index("std") + 1
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor(P.line_strong)
        cell.set_linewidth(0.8)
        cell.set_facecolor("none")
        cell.set_text_props(color=P.text)
        if r == 0 and c > 0:
            cell.set_facecolor(P.soft(P.c2, 0.28))
            cell.set_text_props(weight="bold")
        if c == 0:
            cell.set_facecolor(P.soft(P.dim, 0.10))
            cell.set_text_props(weight="bold")
        if r == std_row:
            cell.set_facecolor(P.soft(P.c4, 0.38))
            cell.set_text_props(weight="bold")
        if c == 1 and r > 0:                      # pixel_0: always 0, useless
            cell.set_text_props(color=P.bad, weight="bold")
    save(fig, "statistics_describe", P)


# ── 2. Standard deviation per pixel: all 64 ────────────────────────────────
def draw_pixel_std(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    colours = [P.bad if s < 0.5 else (P.c4 if s < 3 else P.c2) for s in stds]
    ax.bar(range(64), stds, color=colours, width=0.8, linewidth=0)
    # the bars below 0.5 are nearly invisible: a short mark under each of them
    for i, s in enumerate(stds):
        if s < 0.5:
            ax.plot([i - 0.4, i + 0.4], [-0.16, -0.16], color=P.bad, linewidth=3,
                    solid_capstyle="butt")
    ax.set_xlabel("Pixel index (0-63)")
    ax.set_ylabel("Standard deviation")
    ax.set_xticks([0, 8, 16, 24, 32, 40, 48, 56, 63])
    ax.set_xlim(-1, 64)
    ax.set_ylim(-0.32, 7)
    ax.grid(axis="x", visible=False)
    ax.legend(handles=[Patch(facecolor=P.bad, label="below 0.5: almost none"),
                       Patch(facecolor=P.c4, label="0.5 to 3: a little"),
                       Patch(facecolor=P.c2, label="above 3: a lot")],
              loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3,
              handlelength=1.1, columnspacing=1.4)
    save(fig, "statistics_pixel_std", P)


# ── 3. Useless pixels overlaid on the digit grid ───────────────────────────
def draw_useless(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.5), gridspec_kw=dict(wspace=0.12))
    for ax in axes:
        ax.imshow(mean_img, cmap=P.cmap_ink)
        ax.grid(False)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(True)
    for i, s in enumerate(stds):
        if s < 0.5:
            axes[1].add_patch(plt.Rectangle((i % 8 - 0.42, i // 8 - 0.42), 0.84, 0.84,
                                            facecolor=P.soft(P.bad, 0.22), edgecolor=P.bad,
                                            linewidth=2.2))
    axes[0].set_title("Average of all digits")
    axes[1].set_title("Red: std below 0.5", color=P.bad)
    save(fig, "statistics_useless_pixels", P)


# ── 4. Feature scale problem: three features on wildly different scales ────
def draw_scales(P):
    features = [
        ("bytes_sent", [1_000_000_000, 1_000_000_500], 2_000_000_000, "0 to 2,000,000,000", P.c1),
        ("unique_ports", [443, 80], 65535, "0 to 65,535", P.c2),
        ("syn_flag_ratio", [0.8, 0.1], 1.0, "0 to 1", P.c3),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(6.6, 4.3), gridspec_kw=dict(hspace=0.85))
    for ax, (name, vals, hi, scale, colour) in zip(axes, features):
        ax.barh(["P1", "P2"], vals, color=colour, height=0.62)
        ax.invert_yaxis()
        ax.set_xlim(0, hi)
        ax.set_xticks([])
        ax.grid(False)
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(axis="y", length=0, labelsize=11.5, labelcolor=P.text)
        ax.set_title(name, loc="left", fontsize=12, family="monospace", pad=6)
        ax.set_title(f"scale {scale}", loc="right", fontsize=10.5, color=P.dim,
                     fontweight="normal", pad=6)
        # the full length of the scale, very quiet
        ax.barh([0, 1], [hi, hi], color=P.soft(P.dim, 0.10), height=0.62, zorder=0)
        for i, v in enumerate(vals):
            ax.text(v + hi * 0.015, i, f"{v:,}", ha="left", va="center",
                    fontsize=11.5, fontweight="bold")
    save(fig, "statistics_scale_problem", P)


for P in each_look():
    draw_describe(P)
    draw_pixel_std(P)
    draw_useless(P)
    draw_scales(P)

print("Wrote 4 statistics images in both looks")
