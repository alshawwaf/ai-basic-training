"""
Generate visuals for the Linear Regression lectures (Stage 1.2).
    python portal/static/lecture_assets/_generate_linear_regression.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

from _look import each_look, save

# ── Shared synthetic dataset (EXACTLY matches the labs) ───────────────────
# Reproduces solution_understanding_regression.py:
#   np.random.seed(42); n=500
#   rps = uniform(5, 200, n); response_ms = 1.8 * rps + 30 + N(0, 15)
np.random.seed(42)
N = 500
rps = np.random.uniform(5, 200, N)
response_ms = 1.8 * rps + 30 + np.random.normal(0, 15, N)
X = rps.reshape(-1, 1)
y = response_ms

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)

model = LinearRegression().fit(X_train, y_train)
slope = model.coef_[0]
intercept = model.intercept_
residuals = y_train - model.predict(X_train)
sigma = residuals.std()

# Random draws for pictures 5 and 9: once, in this order, so both looks show the same
np.random.seed(7)
sample_idx = np.random.choice(len(X_train), 30, replace=False)
anomalies = [(x, slope * x + intercept + 3.5 * sigma + np.random.uniform(5, 25))
             for x in (70, 120, 160)]

XLINE = np.linspace(0, 200, 200).reshape(-1, 1)
YLINE = model.predict(XLINE).flatten()


def axis_names(ax):
    ax.set_xlabel("requests_per_second")
    ax.set_ylabel("response_time_ms")


def legend_box(P):
    """A legend that stays readable on top of points."""
    return dict(frameon=True, facecolor=P.card, edgecolor=P.line, framealpha=0.92)


# ── 1. Regression vs Classification ────────────────────────────────────────
def draw_reg_vs_class(P):
    # side by side: the lecture speaks of "left" and "right"
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.9), gridspec_kw=dict(wspace=0.1))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=0.84)

    # Left: regression = a position on a number line
    ax = axes[0]
    ax.set_xlim(-22, 322)
    ax.set_ylim(-0.9, 2.5)
    ax.axis("off")
    ax.set_title("REGRESSION\na number on a line")
    ax.hlines(0, 0, 300, color=P.dim, linewidth=2)
    for x in (0, 100, 200, 300):
        ax.vlines(x, -0.12, 0.12, color=P.dim, linewidth=1.4)
        ax.text(x, -0.5, f"{x} ms", ha="center", va="center", fontsize=10.5, color=P.dim)
    ax.plot([145.2, 145.2], [0, 1.35], color=P.c1, linewidth=2)
    ax.plot([148.0, 148.0], [0, 1.35], color=P.c2, linewidth=2)
    ax.plot(145.2, 0, "o", color=P.c1, markersize=7, zorder=5)
    ax.plot(148.0, 0, "o", color=P.c2, markersize=7, zorder=5)
    ax.text(136, 0.88, "predicted\n145.2", ha="right", va="center", fontsize=12.5,
            color=P.c1, fontweight="bold")
    ax.text(157, 0.88, "actual\n148.0", ha="left", va="center", fontsize=12.5,
            color=P.info, fontweight="bold")
    ax.text(146.6, 1.75, "error = 2.8 ms", ha="center", va="center", fontsize=13,
            fontweight="bold")

    # Right: classification = one of N buckets
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.9, 2.5)
    ax.axis("off")
    ax.set_title("CLASSIFICATION\none of N buckets")
    for x, name, tone in [(0.2, "BENIGN", P.c2), (5.2, "ATTACK", P.bad)]:
        ax.add_patch(FancyBboxPatch((x, -0.65), 4.6, 1.6,
                                    boxstyle="round,pad=0,rounding_size=0.2",
                                    facecolor=P.soft(tone, 0.16), edgecolor=tone, linewidth=2))
        ax.text(x + 2.3, 0.15, name, ha="center", va="center", fontsize=15,
                color=P.info if tone == P.c2 else tone, fontweight="bold")
    ax.annotate("predicted: ATTACK", xy=(7.5, 1.0), xytext=(7.0, 1.8), ha="center",
                va="center", fontsize=12.5, color=P.bad, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=P.bad, lw=1.8, relpos=(0.6, 0)))
    save(fig, "regression_vs_classification", P)


# ── 2. Server scatter plot: the synthetic dataset ─────────────────────────
def draw_scatter(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    ax.scatter(X, y, alpha=0.6, color=P.c2, s=22, edgecolor="none")
    axis_names(ax)
    save(fig, "lr_scatter_raw", P)


def draw_points(ax, P, small=1.0):
    ax.scatter(X_train, y_train, alpha=0.5, color=P.c2, s=20 * small, edgecolor="none",
               label=f"train ({len(X_train)} rows)")
    ax.scatter(X_test, y_test, color=P.c4, s=38 * small, marker="D", edgecolor=P.card,
               linewidth=0.6, label=f"test ({len(X_test)} rows)", zorder=3)


# ── 3. Train/Test split visualisation ─────────────────────────────────────
def draw_split(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.9))
    draw_points(ax, P)
    axis_names(ax)
    ax.legend(loc="upper left", fontsize=11.5, markerscale=1.4, **legend_box(P))
    save(fig, "lr_train_test_split", P)


# ── 4. Data leakage: fit on full vs train only ─────────────────────────────
def draw_leakage(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.7), sharey=True,
                             gridspec_kw=dict(wspace=0.08))
    for ax, title, colour, fit_X, fit_y in [
        (axes[0], "WRONG: fit on\nFULL dataset", P.bad, X, y),
        (axes[1], "RIGHT: fit on\nTRAIN only", P.good, X_train, y_train),
    ]:
        draw_points(ax, P, small=0.7)
        m = LinearRegression().fit(fit_X, fit_y)
        ax.plot(XLINE, m.predict(XLINE), color=colour, linewidth=3, zorder=4)
        ax.set_xlabel("requests_per_second")
        ax.set_title(title, color=colour)
    axes[0].set_ylabel("response_time_ms")
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, ["train points", "test points"], loc="upper center",
               bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=11, markerscale=1.6)
    save(fig, "lr_data_leakage", P)


# ── 5. The fitting process: scatter + line + residuals ────────────────────
def draw_fit(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    xs, ys = X_train[sample_idx].flatten(), y_train[sample_idx]
    ax.vlines(xs, slope * xs + intercept, ys, color=P.dim, linewidth=1.6, zorder=2,
              label="residual (gap)")
    ax.plot(XLINE, YLINE, color=P.c3, linewidth=2.5, zorder=2.5,
            label=f"y = {slope:.2f}x + {intercept:.1f}")
    ax.scatter(xs, ys, color=P.c2, s=48, edgecolor=P.card, linewidth=0.8, zorder=3,
               label="actual")
    axis_names(ax)
    ax.legend(loc="upper left", fontsize=11.5)
    save(fig, "lr_fit_residuals", P)


# ── 6. Slope and intercept annotated on the line ──────────────────────────
def draw_slope(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.plot(XLINE, YLINE, color=P.c3, linewidth=2.5, zorder=3)

    x1, x2 = 100, 150
    y1, y2 = slope * x1 + intercept, slope * x2 + intercept
    ax.fill([x1, x2, x2], [y1, y1, y2], color=P.soft(P.c2, 0.18), zorder=1)
    ax.plot([x1, x2, x2], [y1, y1, y2], "--", color=P.c2, linewidth=2)
    ax.text((x1 + x2) / 2, y1 - 10, "+50 rps", ha="center", va="top", fontsize=12,
            color=P.info, fontweight="bold")
    ax.text(x2 + 4, (y1 + y2) / 2, f"+{slope * 50:.1f} ms", ha="left", va="center",
            fontsize=12, color=P.info, fontweight="bold")
    ax.text(178, 95, f"slope = {slope:.2f}\nms per rps", ha="center", va="center",
            fontsize=12, color=P.info, fontweight="bold")

    ax.plot(0, intercept, "o", color=P.c1, markersize=13, zorder=5, clip_on=False)
    ax.annotate(f"intercept = {intercept:.1f} ms\n(y when x = 0)",
                xy=(2.5, intercept + 5), xytext=(4, 235), va="center",
                fontsize=12, color=P.c1, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=P.c1, lw=1.6,
                                relpos=(0.12, 0), shrinkB=5))
    axis_names(ax)
    ax.set_xlim(-6, 208)
    ax.set_ylim(0, YLINE.max() + 20)
    save(fig, "lr_slope_intercept", P)


# ── 7. Predictions at specific values ─────────────────────────────────────
def draw_predict(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.plot(XLINE, YLINE, color=P.c3, linewidth=2.5, zorder=2)
    for xt in [50, 100, 150]:
        yt = slope * xt + intercept
        ax.plot([xt, xt, 0], [0, yt, yt], "--", color=P.c2, linewidth=1.4)
        ax.plot(xt, yt, "o", color=P.c2, markersize=11, zorder=5)
        ax.text(xt + 5, yt - 9, f"{yt:.1f} ms", va="top", fontsize=12.5,
                color=P.info, fontweight="bold")
    axis_names(ax)
    ax.set_xlim(0, 208)
    ax.set_ylim(0, YLINE.max() + 20)
    ax.set_xticks([0, 50, 100, 150, 200])
    save(fig, "lr_predict_points", P)


# ── 8. Residuals histogram ────────────────────────────────────────────────
def draw_residuals(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.5), gridspec_kw=dict(wspace=0.38))
    ax = axes[0]
    ax.hist(residuals, bins=30, color=P.c2, edgecolor=P.card, linewidth=0.5)
    ax.axvline(0, color=P.text, linewidth=1.8, linestyle="--")
    ax.set_xlabel("residual (ms)")
    ax.set_ylabel("count")
    ax.set_title("Centred on zero")
    ax = axes[1]
    ax.scatter(model.predict(X_train), residuals, alpha=0.55, color=P.c2, s=16, edgecolor="none")
    ax.axhline(0, color=P.text, linewidth=1.8, linestyle="--")
    ax.set_xlabel("predicted (ms)")
    ax.set_ylabel("residual (ms)")
    ax.set_title("No pattern left")
    save(fig, "lr_residuals", P)


# ── 9. The 3σ security baseline ───────────────────────────────────────────
def draw_baseline(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    xf = XLINE.flatten()
    ax.fill_between(xf, YLINE - 3 * sigma, YLINE + 2 * sigma, linewidth=0,
                    color=P.soft(P.good, 0.20), label="normal zone", zorder=0.9)
    ax.fill_between(xf, YLINE + 2 * sigma, YLINE + 3 * sigma, linewidth=0,
                    color=P.soft(P.c4, 0.55), label="warning: +2σ to +3σ", zorder=0.9)
    ax.scatter(X_train, y_train, alpha=0.55, color=P.c2, s=13, edgecolor="none")
    ax.plot(xf, YLINE, color=P.text, linewidth=2, label="baseline (model)")
    ax.plot(xf, YLINE + 3 * sigma, color=P.bad, linewidth=2, linestyle="--",
            label=f"alert above +3σ (+{3 * sigma:.1f} ms)")
    for k, (ax_x, ax_y) in enumerate(anomalies):
        ax.plot(ax_x, ax_y, "X", color=P.bad, markersize=13, markeredgecolor=P.card,
                markeredgewidth=0.9, zorder=10, linestyle="none",
                label="anomaly" if k == 0 else None)
    axis_names(ax)
    ax.set_ylim(-20, 560)
    ax.set_xlim(-3, 203)
    ax.legend(loc="upper left", fontsize=10.5, ncol=2, columnspacing=1.4)
    save(fig, "lr_security_baseline", P)


# ── 10. Two pairs of numbers, two lines ───────────────────────────────────
# The lecture "What Is a Model?" uses all 500 rows, as its lab script does.
def rmse(weight, bias):
    return np.sqrt(np.mean((y - (weight * rps + bias)) ** 2))


def draw_two_lines(P):
    best = LinearRegression().fit(X, y)
    pairs = [(best.coef_[0], best.intercept_, "Best line", P.c3, P.s4, "-", (112, 338)),
             (0.5, 120, "Badly set line", P.c4, P.warn, "--", (205, 128))]
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.scatter(rps, y, alpha=0.42, color=P.c2, s=20, edgecolor="none")
    xs = np.array([0, 205])
    for weight, bias, name, colour, ink, style, place in pairs:
        ax.plot(xs, weight * xs + bias, style, color=colour, linewidth=3, zorder=3)
        ax.text(*place, f"{name}\nweight {weight:.2f}, bias {bias:.0f}\nRMSE {rmse(weight, bias):.1f} ms",
                ha="right", va="center", fontsize=12, color=ink, fontweight="bold", linespacing=1.35)
    axis_names(ax)
    ax.set_xlim(-3, 208)
    ax.set_ylim(0, 425)
    save(fig, "lr_two_lines", P)


for P in each_look():
    draw_two_lines(P)
    draw_reg_vs_class(P)
    draw_scatter(P)
    draw_split(P)
    draw_leakage(P)
    draw_fit(P)
    draw_slope(P)
    draw_predict(P)
    draw_residuals(P)
    draw_baseline(P)

print("Wrote 10 linear-regression images in both looks")
