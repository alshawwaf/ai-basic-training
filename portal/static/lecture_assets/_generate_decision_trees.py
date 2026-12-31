"""
Generate visuals for the four Decision Tree lectures (Stage 1.4).
    python portal/static/lecture_assets/_generate_decision_trees.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split

from _look import each_look, save

CLASS_NAMES = ["benign", "port_scan", "exfil", "DoS"]
MARKERS = ["o", "s", "^", "D"]


def class_colours(P):
    """One colour per class, the same in every picture and on the Explore pages of this lesson."""
    return [P.c2, P.c1, P.c4, P.c3]


# ── Build the lab dataset (matches solution_how_trees_make_decisions.py) ──
np.random.seed(42)
n_per_class = 500

benign = pd.DataFrame({
    'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
    'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
    'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per_class),
    'label': 0,
})
port_scan = pd.DataFrame({
    'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
    'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
    'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
    'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
    'failed_connections': np.random.poisson(4, n_per_class),
    'label': 1,
})
exfil = pd.DataFrame({
    'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
    'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
    'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
    'failed_connections': np.random.poisson(0.7, n_per_class),
    'label': 2,
})
dos = pd.DataFrame({
    'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
    'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
    'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
    'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
    'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
    'failed_connections': np.random.poisson(3, n_per_class),
    'label': 3,
})
df = pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
    frac=1, random_state=42)
# About 8% of the rows get a random label (matches the lab solution files)
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES].values
y = df['label'].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)


def class_legend(where, P, points=False, **kwargs):
    """The four classes in one row above the picture."""
    if points:
        handles = [Line2D([], [], marker=m, linestyle="none", markersize=8, color=c, label=n)
                   for n, c, m in zip(CLASS_NAMES, class_colours(P), MARKERS)]
    else:
        handles = [Patch(facecolor=c, label=n) for n, c in zip(CLASS_NAMES, class_colours(P))]
    opts = dict(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4,
                fontsize=11.5, handlelength=1.1, columnspacing=1.8)
    opts.update(kwargs)
    where.legend(**opts)


# ── 1. Gini impurity intuition: three nodes pure / mixed / max ────────────
def draw_gini(P):
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.2), sharey=True, gridspec_kw=dict(wspace=0.1))
    nodes = [([100, 0, 0, 0], "Pure\nGini = 0.000"),
             ([60, 0, 0, 40], "Two classes\nGini = 0.480"),
             ([25, 25, 25, 25], "Four, equal\nGini = 0.750")]
    for ax, (counts, title) in zip(axes, nodes):
        ax.bar(range(4), counts, color=class_colours(P), width=0.76)
        for k, v in enumerate(counts):
            if v:
                ax.text(k, v + 2, str(v), ha="center", fontsize=11.5, fontweight="bold")
        ax.set_title(title)
        ax.set_xticks([])
        ax.set_xlim(-0.6, 3.6)
        ax.set_ylim(0, 114)
        ax.set_yticks([0, 50, 100])
    axes[0].set_ylabel("samples")
    class_legend(fig, P, loc="upper center", bbox_to_anchor=(0.5, 0.08))
    save(fig, "dt_gini_intuition", P)


# ── 2. Information gain split visualisation ─────────────────────────────
# Hand-built example (matches the lecture's worked numbers exactly):
# 100 samples (60 benign, 40 DoS).  Split on connection_rate ≤ 50:
#   left  child:  58 benign,  2 DoS
#   right child:   2 benign, 38 DoS
def gini_counts(c):
    p = np.array(c) / np.sum(c)
    return 1 - np.sum(p ** 2)


def draw_gain(P):
    parent, left, right = [60, 40], [58, 2], [2, 38]
    g_p, g_l, g_r = gini_counts(parent), gini_counts(left), gini_counts(right)
    weighted = (sum(left) * g_l + sum(right) * g_r) / sum(parent)
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.2), sharey=True, gridspec_kw=dict(wspace=0.1))
    for ax, counts, title in [(axes[0], parent, f"Parent\nGini = {g_p:.3f}"),
                              (axes[1], left, f"Left: rate ≤ 50\nGini = {g_l:.3f}"),
                              (axes[2], right, f"Right: rate > 50\nGini = {g_r:.3f}")]:
        ax.bar(["benign", "DoS"], counts, color=[P.c2, P.c3], width=0.66)
        for k, v in enumerate(counts):
            ax.text(k, v + 1.5, str(v), ha="center", fontsize=12, fontweight="bold")
        ax.set_title(title, fontsize=12)
        ax.set_xlabel(f"{sum(counts)} samples")
        ax.tick_params(axis="x", length=0, labelsize=11, labelcolor=P.text)
        ax.set_ylim(0, 70)
        ax.set_yticks([0, 20, 40, 60])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("samples")
    fig.text(0.5, 1.09, f"gain = {g_p:.3f} − {weighted:.3f} = {g_p - weighted:.3f}",
             ha="center", fontsize=14, color=P.good, fontweight="bold")
    save(fig, "dt_information_gain", P)


# ── 3. Class scatter: connection_rate vs bytes_sent ──────────────────────
def log_axes(ax, P):
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.grid(False)
    ax.minorticks_off()


def draw_scatter(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    for k, colour in enumerate(class_colours(P)):
        mask = y == k
        ax.scatter(df.loc[mask, 'connection_rate'], df.loc[mask, 'bytes_sent'],
                   s=19, alpha=0.62, color=colour, marker=MARKERS[k], edgecolor="none")
    log_axes(ax, P)
    ax.set_xlabel("connection_rate (log)")
    ax.set_ylabel("bytes_sent (log)")
    class_legend(ax, P, points=True)
    save(fig, "dt_class_scatter", P)


# ── 4. Trained tree (depth=4) ───────────────────────────────────────────
# sklearn's plot_tree draws the same tree about 23 inches wide, which cannot be
# read in the page. This draws it from the same fitted model with less text.
full_tree = DecisionTreeClassifier(max_depth=4, random_state=42).fit(X_train, y_train)
SHORT = {'connection_rate': 'rate', 'unique_dest_ports': 'ports', 'duration_seconds': 'duration'}


def draw_tree(P):
    t = full_tree.tree_
    colours = class_colours(P)
    pos, depth, cursor = {}, {}, [0.0]

    def place(n, d):
        depth[n] = d
        kids = [t.children_left[n], t.children_right[n]]
        if kids[0] < 0:
            wide = 1.0 if d == 4 else 0.8
            pos[n] = cursor[0] + wide / 2
            cursor[0] += wide
        else:
            for k in kids:
                place(k, d + 1)
            pos[n] = (pos[kids[0]] + pos[kids[1]]) / 2
    place(0, 0)

    fig, ax = plt.subplots(figsize=(6.6, 5.5))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_xlim(0, 6.6)
    ax.set_ylim(0.2, 5.7)
    ax.axis("off")
    unit = 6.6 / cursor[0]
    level_y = [5.25, 4.1, 2.95, 1.8, 0.62]
    half = [0.34, 0.34, 0.34, 0.34, 0.30]

    for n in pos:
        x, d = pos[n] * unit, depth[n]
        y0 = level_y[d]
        counts = t.value[n][0]
        samples = int(t.n_node_samples[n])
        k = int(np.argmax(counts))
        leaf = t.children_left[n] < 0
        if leaf:
            w = 0.52
            name = CLASS_NAMES[k].replace("_", "\n")
            text = f"{name}\n{samples}"
            h = 0.30 if "\n" not in name else 0.36
            fill, edge = P.soft(colours[k], 0.30), colours[k]
        else:
            feat = FEATURES[t.feature[n]]
            w = [1.48, 1.48, 1.40, 0.96][d]
            feat = SHORT.get(feat, feat) if d == 3 else feat
            limit = f"{t.threshold[n]:,.2f}"
            text = f"{feat}\n≤ {limit}\n{samples} rows"
            h, fill, edge = half[d], P.soft(P.dim, 0.07), P.line_strong
            for side, kid in (("yes", t.children_left[n]), ("no", t.children_right[n])):
                kx, ky = pos[kid] * unit, level_y[depth[kid]]
                ax.plot([x, x, kx, kx], [y0 - h, y0 - h - 0.2, y0 - h - 0.2, ky + 0.2],
                        color=P.dim, linewidth=1.3, zorder=0, solid_joinstyle="round")
                if d < 2:
                    ax.text((x + kx) / 2, y0 - h - 0.17, side, ha="center", va="bottom",
                            fontsize=11, color=P.dim)
        x = min(max(x, w / 2 + 0.01), 6.59 - w / 2)
        ax.add_patch(FancyBboxPatch((x - w / 2, y0 - h), w, 2 * h, linewidth=1.3,
                                    boxstyle="round,pad=0,rounding_size=0.06",
                                    facecolor=fill, edgecolor=edge))
        ax.text(x, y0, text, ha="center", va="center", linespacing=1.25,
                fontsize=10 if leaf or d == 3 else 10.5,
                fontweight="bold" if n == 0 else "normal")
    save(fig, "dt_tree_depth4", P)


# ── 5. Decision regions on a 2D slice (connection_rate, bytes_sent) ───
# Train a 2-feature tree and plot regions
two_features_idx = [FEATURES.index('connection_rate'), FEATURES.index('bytes_sent')]
X_train_2 = X_train[:, two_features_idx]
xs = np.logspace(np.log10(0.88 * max(1, X_train_2[:, 0].min())), np.log10(1.12 * X_train_2[:, 0].max()), 500)
ys = np.logspace(np.log10(0.85 * max(40, X_train_2[:, 1].min())), np.log10(1.15 * X_train_2[:, 1].max()), 500)
XX, YY = np.meshgrid(xs, ys)


def region_plot(ax, P, depth_, size):
    m = DecisionTreeClassifier(max_depth=depth_, random_state=42).fit(X_train_2, y_train)
    Z = m.predict(np.c_[XX.ravel(), YY.ravel()]).reshape(XX.shape)
    colours = class_colours(P)
    ax.pcolormesh(XX, YY, Z, cmap=ListedColormap([P.soft(c, 0.30) for c in colours]),
                  vmin=-0.5, vmax=3.5, shading="auto", rasterized=True)
    for k in range(4):
        mask = y_train == k
        ax.scatter(X_train_2[mask, 0], X_train_2[mask, 1], s=size, color=colours[k],
                   marker=MARKERS[k], edgecolor=P.card, linewidth=0.25, alpha=0.9)
    log_axes(ax, P)
    ax.set_xlim(xs[0], xs[-1])
    ax.set_ylim(ys[0], ys[-1])
    return m


def draw_regions(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    region_plot(ax, P, 4, 17)
    ax.set_xlabel("connection_rate (log)")
    ax.set_ylabel("bytes_sent (log)")
    class_legend(ax, P, points=True)
    save(fig, "dt_decision_regions", P)


# ── 6. Feature importance bar chart ────────────────────────────────────
imp = full_tree.feature_importances_
top3_idx = list(np.argsort(imp)[-3:][::-1])


def draw_importance(P):
    order = np.argsort(imp)
    fig, ax = plt.subplots(figsize=(6.6, 3.5))
    ax.barh([FEATURES[i] for i in order], imp[order], height=0.66,
            color=[P.c1 if i in top3_idx else P.c2 for i in order])
    for k, v in enumerate(imp[order]):
        ax.text(v + 0.006, k, f"{v:.3f}", va="center", fontsize=12,
                fontweight="bold" if order[k] in top3_idx else "normal")
    ax.set_xlabel("importance (all six sum to 1.0)")
    ax.set_xlim(0, imp.max() * 1.18)
    ax.tick_params(axis="y", length=0, labelsize=11.5, labelcolor=P.text)
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Patch(facecolor=P.c1, label="top 3"), Patch(facecolor=P.c2, label="the rest")],
              loc="lower right", fontsize=11.5)
    save(fig, "dt_feature_importance", P)


# ── 7. Top-3 vs full feature accuracy comparison ───────────────────────
small_tree = DecisionTreeClassifier(max_depth=4, random_state=42).fit(
    X_train[:, top3_idx], y_train)
acc_full = full_tree.score(X_test, y_test)
acc_small = small_tree.score(X_test[:, top3_idx], y_test)


def draw_top3(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.5))
    names = ["all 6 features", "top 3 features:\n" + ", ".join(FEATURES[i] for i in top3_idx[:2])
             + ",\n" + FEATURES[top3_idx[2]]]
    ax.bar([0, 1], [acc_full, acc_small], color=[P.c2, P.c1], width=0.5)
    for k, v in enumerate([acc_full, acc_small]):
        ax.text(k, v + 0.02, f"{v:.3f}", ha="center", fontsize=14, fontweight="bold")
    ax.set_xticks([0, 1], names)
    ax.tick_params(axis="x", length=0, labelsize=11, labelcolor=P.text)
    ax.set_xlim(-0.55, 1.6)
    ax.set_ylabel("test accuracy")
    ax.set_ylim(0, 1.0)
    ax.grid(axis="x", visible=False)
    save(fig, "dt_top3_comparison", P)


# ── 8. Depth sweep: train vs test accuracy ──────────────────────────────
depths = list(range(1, 16))
train_acc, test_acc = [], []
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, random_state=42).fit(X_train, y_train)
    train_acc.append(m.score(X_train, y_train))
    test_acc.append(m.score(X_test, y_test))
best_depth = depths[int(np.argmax(test_acc))]


def draw_sweep(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.fill_between(depths, train_acc, test_acc, color=P.soft(P.bad, 0.22), linewidth=0, zorder=0.9)
    ax.axvline(best_depth, color=P.c1, linestyle=":", linewidth=2.4)
    ax.plot(depths, train_acc, "-o", color=P.c2, linewidth=2.4, markersize=6, label="train accuracy")
    ax.plot(depths, test_acc, "--s", color=P.c3, linewidth=2.4, markersize=6, label="test accuracy")
    ax.text(best_depth + 0.25, 0.68, f"sweet spot:\ndepth = {best_depth}", fontsize=12,
            color=P.c1, fontweight="bold", va="center")
    ax.text(2.7, 0.55, "underfit", fontsize=12, color=P.dim, fontweight="bold")
    ax.text(12.9, 0.888, "overfit gap", fontsize=12, color=P.bad, fontweight="bold",
            ha="center", va="center")
    ax.set_xlabel("max_depth")
    ax.set_ylabel("accuracy")
    ax.set_xticks(depths)
    ax.set_ylim(0.44, 1.01)
    ax.legend(loc="lower right", fontsize=12)
    save(fig, "dt_depth_sweep", P)


# ── 9. Three trees side by side: depth 1, sweet, 15 ────────────────────
def draw_overfit(P):
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.4), sharey=True, gridspec_kw=dict(wspace=0.08))
    for ax, d, word in zip(axes, (1, best_depth, 15), ("underfit", "good fit", "overfit")):
        m = region_plot(ax, P, d, 5)
        ax.set_title(f"depth {d}: {word}\ntrain {m.score(X_train_2, y_train):.3f}\n"
                     f"test {m.score(X_test[:, two_features_idx], y_test):.3f}", fontsize=11.5)
        ax.set_xticks([10, 100])
        ax.minorticks_off()
        ax.set_xlabel("connection_rate")
    axes[0].set_ylabel("bytes_sent")
    class_legend(fig, P, points=True, loc="upper center", bbox_to_anchor=(0.5, -0.03))
    save(fig, "dt_overfit_compare", P)


for P in each_look():
    draw_gini(P)
    draw_gain(P)
    draw_scatter(P)
    draw_tree(P)
    draw_regions(P)
    draw_importance(P)
    draw_top3(P)
    draw_sweep(P)
    draw_overfit(P)

print("Wrote 9 decision-tree images in both looks")
