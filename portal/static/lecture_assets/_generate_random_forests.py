"""
Generate visuals for the four Random Forest lectures (Stage 2.2).
    python portal/static/lecture_assets/_generate_random_forests.py

Reproduces the synthetic PE-file dataset (8,000 files, 7 features, 15% wrong labels) and
trains the same trees / forests the four solution_*.py files do.

The numbers are worked out once; then every picture is drawn for the light
look ("x.png") and for the dark look ("x.dark.png"), see _look.py. In all of
them the single tree has the first series colour and the forest the second.
"""
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from _look import each_look, save

# ── Reproduce the PE feature dataset (matches every Stage 2.2 solution) ───────
np.random.seed(42)
n = 8000
# Shared "build style" of each file: it moves entropy, virtual size and code size together
style = np.random.normal(0, 1, n)
s_ben, s_mal = style[:n//2], style[n//2:]
benign = pd.DataFrame({
    'file_entropy': (5.7 + 0.75*s_ben + np.random.normal(0, 0.25, n//2)).clip(3, 8),
    'num_sections': np.random.poisson(4, n//2).clip(2, 15),
    'num_imports': np.random.normal(80, 30, n//2).clip(0, 200).astype(int),
    'has_packer_sig': (np.random.rand(n//2) < 0.05).astype(int),
    'virtual_size_ratio': (1.6 + 0.55*s_ben + np.random.normal(0, 0.2, n//2)).clip(0.5, 8),
    'code_section_size': (50000 + 19000*s_ben + np.random.normal(0, 6000, n//2)).clip(500, 200000).astype(int),
    'import_entropy': np.random.normal(4.2, 0.8, n//2).clip(0.5, 6),
    'label': 0
})
malware = pd.DataFrame({
    'file_entropy': (6.7 + 0.75*s_mal + np.random.normal(0, 0.25, n//2)).clip(3, 8),
    'num_sections': np.random.poisson(5, n//2).clip(2, 15),
    'num_imports': np.random.normal(55, 30, n//2).clip(0, 200).astype(int),
    'has_packer_sig': (np.random.rand(n//2) < 0.68).astype(int),
    'virtual_size_ratio': (2.3 + 0.55*s_mal + np.random.normal(0, 0.2, n//2)).clip(0.5, 8),
    'code_section_size': (35000 + 19000*s_mal + np.random.normal(0, 6000, n//2)).clip(500, 200000).astype(int),
    'import_entropy': np.random.normal(3.6, 0.8, n//2).clip(0.5, 6),
    'label': 1
})
df = pd.concat([benign, malware], ignore_index=True)
# Label noise: about 15% of the files carry the wrong verdict, as can happen in real feeds
wrong = np.random.rand(n) < 0.15
df.loc[wrong, 'label'] = 1 - df.loc[wrong, 'label']
df = df.sample(frac=1, random_state=42)
FEATURES = ['file_entropy', 'num_sections', 'num_imports', 'has_packer_sig',
            'virtual_size_ratio', 'code_section_size', 'import_entropy']
X = df[FEATURES]
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
feature_cols = FEATURES
AFTER_DATA = np.random.get_state()   # the labs continue from this random state

# ── Train baseline single tree and forest (used by several plots) ─────────────
single_tree = DecisionTreeClassifier(max_depth=None, random_state=42).fit(X_train, y_train)
forest = RandomForestClassifier(n_estimators=100, oob_score=True,
                                random_state=42, n_jobs=-1).fit(X_train, y_train)

single_train = accuracy_score(y_train, single_tree.predict(X_train))
single_test  = accuracy_score(y_test,  single_tree.predict(X_test))
forest_train = accuracy_score(y_train, forest.predict(X_train))
forest_test  = accuracy_score(y_test,  forest.predict(X_test))
forest_oob   = forest.oob_score_

print(f"Single tree:   train={single_train:.3f} test={single_test:.3f}")
print(f"Random forest: train={forest_train:.3f} test={forest_test:.3f} oob={forest_oob:.3f}")


def importance_runs(n_runs=20):
    """Importances of 20 trees and 20 forests, each pair on one fresh bootstrap sample (as in lab 3)."""
    tree_imps   = np.zeros((n_runs, len(feature_cols)))
    forest_imps = np.zeros((n_runs, len(feature_cols)))
    np.random.set_state(AFTER_DATA)
    for i in range(n_runs):
        idx = np.random.choice(len(X_train), len(X_train), replace=True)
        Xb, yb = X_train.iloc[idx], y_train.iloc[idx]
        tree_imps[i] = DecisionTreeClassifier(max_depth=None, random_state=i).fit(Xb, yb).feature_importances_
        forest_imps[i] = RandomForestClassifier(n_estimators=100, random_state=i, n_jobs=-1).fit(Xb, yb).feature_importances_
    return tree_imps, forest_imps


def variance_runs(n_runs=20):
    """Test accuracy of 20 trees and 20 forests, each pair on one fresh bootstrap sample (as in lab 1)."""
    tree_accs, forest_accs = [], []
    # Same draws as lab 1: ten bootstrap samples for the manual bagging, then a fresh one per run
    np.random.set_state(AFTER_DATA)
    for _ in range(10):
        np.random.choice(len(X_train), len(X_train), replace=True)
    for i in range(n_runs):
        idx = np.random.choice(len(X_train), len(X_train), replace=True)
        Xb, yb = X_train.iloc[idx], y_train.iloc[idx]
        t = DecisionTreeClassifier(max_depth=None, random_state=i).fit(Xb, yb)
        tree_accs.append(accuracy_score(y_test, t.predict(X_test)))
        rf = RandomForestClassifier(n_estimators=100, random_state=i, n_jobs=-1).fit(Xb, yb)
        forest_accs.append(accuracy_score(y_test, rf.predict(X_test)))
    return np.array(tree_accs), np.array(forest_accs)


def tree_count_runs():
    """Test accuracy and training time for more and more trees."""
    accs, times = [], []
    for nt in TREE_COUNTS:
        # CPU time on one core: other programs on the computer hardly disturb it
        t0 = time.process_time()
        rf = RandomForestClassifier(n_estimators=nt, random_state=42, n_jobs=1).fit(X_train, y_train)
        times.append(time.process_time() - t0)
        accs.append(accuracy_score(y_test, rf.predict(X_test)))
    return accs, times


def max_features_runs():
    """OOB scores: the test set is not used for tuning."""
    return [RandomForestClassifier(n_estimators=100, max_features=mf, oob_score=True,
                                   random_state=42, n_jobs=-1).fit(X_train, y_train).oob_score_
            for mf in MAX_FEATURES]


TREE_COUNTS  = [1, 5, 10, 25, 50, 100, 200, 500]
MAX_FEATURES = [1, 2, 3, 4, 5, 'sqrt', 'log2', None]

tree_imps, forest_imps = importance_runs()
tree_accs, forest_accs = variance_runs()
count_accs, count_times = tree_count_runs()
max_features_oob = max_features_runs()
# 200 trees, as in lab 1
rf200 = RandomForestClassifier(n_estimators=200, oob_score=True, random_state=42, n_jobs=-1).fit(X_train, y_train)
oob200, test200 = rf200.oob_score_, accuracy_score(y_test, rf200.predict(X_test))


def on(P, fill):
    """The text colour that reads best on a filled area: dark or light ink."""
    lum = lambda c: sum(w * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
                        for w, v in zip((0.2126, 0.7152, 0.0722), to_rgb(c)))
    ratio = lambda a, b: (max(lum(a), lum(b)) + 0.05) / (min(lum(a), lum(b)) + 0.05)
    return max((P.text, P.card), key=lambda ink: ratio(ink, fill))


def canvas(height):
    """An empty drawing area 66 units wide: one unit is 0.1 inch in both directions."""
    fig = plt.figure(figsize=(6.68, (height + 0.8) / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-0.4, 66.4); ax.set_ylim(-0.4, height + 0.4)   # room for the edges of the boxes
    ax.axis("off")
    return fig, ax


def box(ax, P, x, y, w, h, label, colour, solid=False, **text):
    """A rounded box: a soft fill with a coloured edge, or filled with the colour."""
    face = colour if solid else P.soft(colour, 0.14)
    ax.add_patch(FancyBboxPatch((x + 0.4, y + 0.4), w - 0.8, h - 0.8,
                                boxstyle="round,pad=0.4,rounding_size=0.9",
                                facecolor=face, edgecolor=colour, linewidth=1.4))
    style = dict(ha="center", va="center", color=on(P, face), fontsize=10.5, linespacing=1.35)
    style.update(text)
    ax.text(x + w / 2, y + h / 2, label, **style)


def cell(ax, P, x, y, w, h, label, face=None, **text):
    """One cell of a table."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=face or P.soft(P.dim, 0.05),
                           edgecolor=P.line_strong, linewidth=0.8))
    style = dict(ha="center", va="center", color=on(P, face) if face else P.text, fontsize=10.5)
    style.update(text)
    ax.text(x + w / 2, y + h / 2, label, **style)


def arrow(ax, start, end, colour, style="-"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=15, color=colour,
                                 linewidth=1.8, linestyle=style, shrinkA=0, shrinkB=0))


def upright_bars(ax):
    """Bars that stand on the names of the groups: only the level lines stay."""
    ax.grid(False, axis="x")
    ax.tick_params(axis="x", length=0, labelsize=11)


# ══════════════════════════════════════════════════════════════════════════════
# 1. rf_overfit_gap — single tree train vs test bars
# ══════════════════════════════════════════════════════════════════════════════
def viz_overfit_gap(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.bar(["Training accuracy", "Test accuracy"], [single_train, single_test], width=0.62, color=P.c1)
    ax.set_ylim(0, 1.12)
    ax.set_xlim(-0.5, 1.95)
    ax.set_ylabel("accuracy")
    upright_bars(ax)
    for x, v in enumerate([single_train, single_test]):
        ax.text(x, v - 0.03, f"{v:.3f}", ha="center", va="top", fontsize=13, fontweight="bold",
                color=on(P, P.c1))
    ax.plot([0.31, 1.31], [single_train] * 2, color=P.warn, linestyle="--", lw=1.4)
    ax.annotate("", xy=(1, single_test), xytext=(1, single_train),
                arrowprops=dict(arrowstyle="<->", color=P.warn, lw=2.2, shrinkA=1, shrinkB=1))
    ax.text(1.38, (single_train + single_test) / 2, f"overfit gap\n= {single_train - single_test:.3f}",
            ha="left", va="center", fontsize=12, color=P.warn, fontweight="bold")
    save(fig, "rf_overfit_gap", P)


# ══════════════════════════════════════════════════════════════════════════════
# 2. rf_bagging_flow — bootstrap → trees → vote diagram
# ══════════════════════════════════════════════════════════════════════════════
def viz_bagging_flow(P):
    fig, ax = canvas(45)
    box(ax, P, 20, 39.5, 26, 5, "Training data (N rows)", P.neutral, fontsize=11.5)
    for name, vote, x in (("1", 1, 7), ("2", 0, 23), ("3", 1, 39), ("K", 1, 59)):
        arrow(ax, (33 + (x - 33) * 0.35, 39.2), (x, 33.3), P.dim)
        box(ax, P, x - 7, 28, 14, 5, f"Sample {name}", P.c2, fontsize=11.5)
        arrow(ax, (x, 27.7), (x, 23.3), P.dim)
        box(ax, P, x - 7, 18, 14, 5, f"Tree {name}", P.c1, fontsize=11.5)
        arrow(ax, (x, 17.7), (x, 13.9), P.dim)
        # a filled circle votes 1, an open circle votes 0
        ax.add_patch(Circle((x, 11.2), 2.3, facecolor=P.text if vote else P.card, edgecolor=P.text, linewidth=1.8))
        ax.text(x, 11.1, str(vote), ha="center", va="center", fontsize=13, fontweight="bold",
                color=P.card if vote else P.text)
        arrow(ax, (x, 8.6), (33 + (x - 33) * 0.45, 5.5), P.dim)
    for y in (30.5, 20.5, 11.2):
        ax.text(49, y, "…", ha="center", va="center", fontsize=16, color=P.dim)
    box(ax, P, 13, 0.2, 40, 5, "Majority vote → final prediction = 1", P.text, solid=True,
        fontsize=11.5, fontweight="bold")
    save(fig, "rf_bagging_flow", P)


# ══════════════════════════════════════════════════════════════════════════════
# 3. rf_variance_reduction — 20 single trees vs 20 forests scatter
# ══════════════════════════════════════════════════════════════════════════════
def viz_variance_reduction(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    runs = range(len(tree_accs))
    for accs, colour, marker, name in ((forest_accs, P.c2, "s", "Random forest"), (tree_accs, P.c1, "o", "Single tree")):
        ax.scatter(runs, accs, s=62, color=colour, marker=marker, zorder=3,
                   label=f"{name}:  μ={accs.mean():.3f}, σ={accs.std():.3f}")
        ax.axhline(accs.mean(), color=colour, linestyle="--", linewidth=1.3)
    ax.text(9.5, (max(tree_accs) + min(forest_accs)) / 2,
            f"σ ratio: a single tree is {tree_accs.std() / forest_accs.std():.1f}× more variable",
            fontsize=11.5, fontweight="bold", ha="center", va="center")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), handletextpad=0.2)
    ax.grid(False)
    ax.set_xticks(range(0, len(tree_accs), 2))
    ax.set_xlabel("run (each on a fresh bootstrap sample)")
    ax.set_ylabel("test accuracy")
    ax.set_ylim(min(tree_accs) - 0.01, max(forest_accs) + 0.01)
    save(fig, "rf_variance_reduction", P)


# ══════════════════════════════════════════════════════════════════════════════
# 4. rf_oob_concept — out-of-bag samples diagram
# ══════════════════════════════════════════════════════════════════════════════
def viz_oob_concept(P):
    fig, ax = canvas(23)
    n_cells = 30
    rng = np.random.default_rng(0)
    chosen = set(rng.choice(n_cells, size=int(n_cells*0.63), replace=False))
    ax.text(0, 21.3, "Training rows, as one tree sees them", fontsize=11.5, fontweight="bold", va="center")
    for i in range(n_cells):
        ax.add_patch(Rectangle((i * 2.2, 14), 1.9, 5.4,
                               facecolor=P.c1 if i in chosen else P.c2, edgecolor="none"))
    for y, colour, text in ((9.3, P.c1, "in the bootstrap sample (≈ 63%): used for fit"),
                            (5.6, P.c2, "out-of-bag (≈ 37%): free validation set")):
        ax.add_patch(Rectangle((0, y), 2.4, 2.4, facecolor=colour, edgecolor="none"))
        ax.text(3.8, y + 1.15, text, va="center", fontsize=11.5)
    ax.text(0, 1.6, f"Lab forest, 200 trees:  oob_score_ = {oob200:.3f}   test = {test200:.3f}",
            fontsize=11.5, fontweight="bold", va="center")
    save(fig, "rf_oob_concept", P)


# ══════════════════════════════════════════════════════════════════════════════
# 5. rf_feature_subsampling — feature pool → random subset per tree
# ══════════════════════════════════════════════════════════════════════════════
def viz_feature_subsampling(P):
    pool = ['file_entropy', 'has_packer_sig', 'virtual_size_ratio',
            'num_imports', 'import_entropy', 'code_section_size', 'num_sections']
    subsets = [
        (['file_entropy', 'num_sections'],        'file_entropy'),
        (['virtual_size_ratio', 'num_imports'],   'virtual_size_ratio'),
        (['file_entropy', 'import_entropy'],      'file_entropy'),
    ]
    fig, ax = canvas(38.5)
    top = 34.5
    ax.text(0, top + 2.6, "Pool: all 7 features", fontsize=11.5, fontweight="bold", va="center")
    for t in range(3):
        ax.text(23 + t * 14.5 + 7, top + 2.6, f"Tree {t + 1}", fontsize=11.5, fontweight="bold",
                ha="center", va="center")
    for r, feature in enumerate(pool):
        y = top - 4.2 * (r + 1)
        ax.text(0, y + 1.9, feature, fontsize=10.5, family="monospace", va="center")
        for t, (subset, chosen) in enumerate(subsets):
            x = 23 + t * 14.5
            if feature == chosen:
                cell(ax, P, x, y, 14, 3.8, "splits here", P.c1, fontsize=11, fontweight="bold")
            elif feature in subset:
                cell(ax, P, x, y, 14, 3.8, "drawn", P.soft(P.c1, 0.25), fontsize=11)
            else:
                cell(ax, P, x, y, 14, 3.8, "–", color=P.dim)
    ax.text(0, 1.6, "max_features='sqrt': 2 of 7 features are drawn at every split (√7 ≈ 2.6)",
            fontsize=10.5, color=P.dim, va="center")
    save(fig, "rf_feature_subsampling", P)


# ══════════════════════════════════════════════════════════════════════════════
# 6. rf_tree_vs_forest — side-by-side comparison bar chart
# ══════════════════════════════════════════════════════════════════════════════
def viz_tree_vs_forest(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    x = np.arange(2); w = 0.38
    for shift, vals, name, colour in ((-w/2, [single_train, single_test], "Single tree", P.c1),
                                      (w/2, [forest_train, forest_test], "Random forest", P.c2)):
        ax.bar(x + shift, vals, w - 0.02, label=name, color=colour)
        for xi, v in zip(x + shift, vals):
            ax.text(xi, v - 0.03, f"{v:.3f}", ha="center", va="top", fontsize=12, fontweight="bold",
                    color=on(P, colour))
    ax.set_xticks(x); ax.set_xticklabels(["Train accuracy", "Test accuracy"])
    ax.set_ylim(0, 1.05); ax.set_ylabel("accuracy")
    ax.set_xlim(-0.45, 1.95)
    upright_bars(ax)
    ax.axhline(forest_oob, color=P.text, linestyle=":", lw=1.6)
    ax.text(1.94, forest_oob + 0.02, f"forest OOB\n= {forest_oob:.3f}", fontsize=11, ha="right", va="bottom",
            fontweight="bold")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, "rf_tree_vs_forest", P)


# ══════════════════════════════════════════════════════════════════════════════
# 7. rf_feature_importance_bars — sorted bar chart with error bars
# ══════════════════════════════════════════════════════════════════════════════
def feature_rows(ax, order):
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([feature_cols[i] for i in order], fontsize=11)
    ax.tick_params(axis="y", length=0)
    ax.grid(False, axis="y")
    ax.invert_yaxis()


def viz_feature_importance_bars(P):
    mean = forest_imps.mean(axis=0); std = forest_imps.std(axis=0)
    order = np.argsort(mean)[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    ax.barh(range(len(order)), mean[order], xerr=std[order], height=0.7, color=P.c2, capsize=4,
            error_kw=dict(ecolor=P.text, lw=1.7, capthick=1.7))
    feature_rows(ax, order)
    ax.set_xlabel("mean Gini importance (20 forests, error bar = std)")
    for y, v in enumerate(mean[order]):
        ax.text(0.004, y, f"{v:.3f}", va="center", fontsize=11, color=on(P, P.c2), fontweight="bold")
    save(fig, "rf_feature_importance_bars", P)


# ══════════════════════════════════════════════════════════════════════════════
# 8. rf_importance_stability — single tree std vs forest std
# ══════════════════════════════════════════════════════════════════════════════
def viz_importance_stability(P):
    tree_std = tree_imps.std(axis=0); forest_std = forest_imps.std(axis=0)
    order = np.argsort(tree_std)[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    y_pos = np.arange(len(order)); w = 0.4
    ax.barh(y_pos - w/2, tree_std[order],   w, color=P.c1, label="Single tree")
    ax.barh(y_pos + w/2, forest_std[order], w, color=P.c2, label="Random forest")
    feature_rows(ax, order)
    ax.set_xlabel("std of the importance across 20 runs (lower = more stable)")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    ax.text(0.99, 0.05, f"on average {tree_std.mean() / forest_std.mean():.1f}× more\nstable in the forest",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=11.5, fontweight="bold")
    save(fig, "rf_importance_stability", P)


# ══════════════════════════════════════════════════════════════════════════════
# 9. rf_learning_curve — n_estimators vs accuracy
# ══════════════════════════════════════════════════════════════════════════════
def viz_learning_curve(P):
    accs = count_accs
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(TREE_COUNTS, accs, marker="o", color=P.c2, linewidth=2.4, markersize=9)
    # the elbow is the smallest forest within 0.5% of the best accuracy, as in lab 4
    elbow = next(n for n, a in zip(TREE_COUNTS, accs) if max(accs) - a < 0.005)
    for x, a in zip(TREE_COUNTS, accs):
        # keep the labels clear of the curve and of the dashed line
        shift, side = ((3, -18) if x == 25 else (9, -13), "left") if x <= 25 else ((-6, 10), "right") if x == elbow else ((0, 10), "center")
        ax.annotate(f"{a:.3f}", (x, a), xytext=shift, textcoords="offset points", ha=side, fontsize=10.5)
    ax.set_ylim(min(accs) - 0.014, max(accs) + 0.018)
    ax.set_xscale("log")
    ax.set_xticks(TREE_COUNTS)
    ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
    ax.minorticks_off()
    ax.grid(False, axis="x")
    ax.set_xlabel("n_estimators (log scale)")
    ax.set_ylabel("test accuracy")
    ax.axvline(elbow, color=P.good, linestyle="--", linewidth=2, zorder=1.5)
    ax.text(elbow*1.1, min(accs) + 0.005, f"elbow = {elbow}\n(within 0.5%\nof the best)",
            color=P.good, fontsize=11.5, fontweight="bold")
    save(fig, "rf_learning_curve", P)


# ══════════════════════════════════════════════════════════════════════════════
# 10. rf_max_features — bar chart for max_features comparison
# ══════════════════════════════════════════════════════════════════════════════
def viz_max_features(P):
    accs = max_features_oob
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.bar([f"{o}\n(default)" if o == 'sqrt' else str(o) for o in MAX_FEATURES], accs, width=0.74,
           color=[P.c2 if o == 'sqrt' else P.soft(P.dim, 0.40) for o in MAX_FEATURES])
    ax.set_ylim(min(accs) - 0.01, max(accs) + 0.004)
    upright_bars(ax)
    ax.grid(False)
    ax.set_ylabel(f"OOB score (axis starts at {min(accs) - 0.01:.3f})")
    ax.set_xlabel("max_features")
    for x, v in enumerate(accs):
        ax.text(x, v + 0.0003, f"{v:.3f}", ha="center", va="bottom", fontsize=10.5, fontweight="bold")
    save(fig, "rf_max_features", P)


# ══════════════════════════════════════════════════════════════════════════════
# 11. rf_time_vs_accuracy — scatter sweet spot plot
# ══════════════════════════════════════════════════════════════════════════════
def viz_time_vs_accuracy(P):
    times, accs = count_times, count_accs
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.scatter(times, accs, s=95, color=P.c2, edgecolor=P.card, linewidth=1, zorder=3)
    for t, a, n in zip(times, accs, TREE_COUNTS):
        # keep the labels of close dots apart
        shift = (9, -4) if n <= 10 else (7, -16) if n in (25, 100) else (4, 9)
        best = n == 50
        ax.annotate(f"n={n}", (t, a), xytext=shift, textcoords="offset points",
                    fontsize=11, color=P.good if best else P.text, fontweight="bold" if best else "normal")
        if best:
            ax.scatter([t], [a], s=260, facecolor="none", edgecolor=P.good, linewidth=2.2, zorder=4)
            ax.annotate("sweet spot", (t, a), xytext=(4, 24), textcoords="offset points",
                        fontsize=11.5, color=P.good, fontweight="bold")
    ax.set_ylim(min(accs) - 0.008, max(accs) + 0.025)
    ax.set_xlim(-0.02 * max(times), max(times) * 1.1)
    ax.set_xlabel("training time (CPU seconds on one core)")
    ax.set_ylabel("test accuracy")
    save(fig, "rf_time_vs_accuracy", P)


if __name__ == "__main__":
    pictures = [viz_overfit_gap, viz_bagging_flow, viz_variance_reduction, viz_oob_concept,
                viz_feature_subsampling, viz_tree_vs_forest, viz_feature_importance_bars,
                viz_importance_stability, viz_learning_curve, viz_max_features, viz_time_vs_accuracy]
    for P in each_look():
        for picture in pictures:
            picture(P)
        print(f"  {len(pictures)} random forest pictures written for the {P.look} look")
    print("importance", dict(zip(feature_cols, forest_imps.mean(axis=0).round(3))))
    print("std tree", tree_imps.std(axis=0).round(3), "std forest", forest_imps.std(axis=0).round(3))
    print("trees", dict(zip(TREE_COUNTS, np.round(count_accs, 3))), np.round(count_times, 2))
    print("max_features", dict(zip(map(str, MAX_FEATURES), np.round(max_features_oob, 3))), f"oob200 {oob200:.3f} {test200:.3f}")
