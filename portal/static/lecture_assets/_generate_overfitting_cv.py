"""
Generate visuals for the four Overfitting / Cross-Validation lectures (Stage 2.4).
    python portal/static/lecture_assets/_generate_overfitting_cv.py

Reproduces the synthetic intrusion dataset of the lesson (2 000 samples,
6 features, overlapping classes, about 10% wrong labels) and runs the same
depth sweeps and CV runs the four solution_*.py files do.

The numbers are worked out once; then every picture is drawn for the light
look ("x.png") and for the dark look ("x.dark.png"), see _look.py.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import (train_test_split, cross_val_score,
                                     learning_curve, validation_curve)
from sklearn.decomposition import PCA

from _look import each_look, save

# ── Reproduce the lab dataset (matches every Stage 2.4 solution) ─────────────
np.random.seed(42)
n_per = 1000

benign = pd.DataFrame({
    'connection_rate': np.random.normal(20, 8, n_per).clip(1, 60),
    'bytes_sent': np.random.normal(8000, 3000, n_per).clip(100, 30000),
    'bytes_received': np.random.normal(8000, 2500, n_per).clip(100, 20000),
    'unique_dest_ports': np.random.poisson(4, n_per).clip(1, 20),
    'duration_seconds': np.random.normal(30, 10, n_per).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per),
    'label': 0})

attack = pd.DataFrame({
    'connection_rate': np.random.normal(35, 12, n_per).clip(1, 120),
    'bytes_sent': np.random.normal(14000, 5000, n_per).clip(100, 60000),
    'bytes_received': np.random.normal(5000, 2500, n_per).clip(0, 20000),
    'unique_dest_ports': np.random.normal(10, 4, n_per).clip(1, 40).astype(int),
    'duration_seconds': np.random.normal(18, 10, n_per).clip(0.1, 120),
    'failed_connections': np.random.poisson(2.5, n_per),
    'label': 1})

df = pd.concat([benign, attack], ignore_index=True).sample(frac=1, random_state=42)

# Real labels are never perfect: about 10% of the flows are mislabelled.
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES].values
y = df['label'].values

# Three-way split (Exercise 1) and two-way split (Exercises 3 & 4)
X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.25, random_state=42, stratify=y_temp)

X_train_all = X_temp  # 80% — used by k-fold CV exercises
y_train_all = y_temp


def on(P, fill):
    """The text colour that reads best on a filled area: dark or light ink."""
    lum = lambda c: sum(w * (v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
                        for w, v in zip((0.2126, 0.7152, 0.0722), to_rgb(c)))
    ratio = lambda a, b: (max(lum(a), lum(b)) + 0.05) / (min(lum(a), lum(b)) + 0.05)
    return max((P.text, P.card), key=lambda ink: ratio(ink, fill))


# ── Numbers of the pictures ──────────────────────────────────────────────────
def tree(depth):
    return DecisionTreeClassifier(max_depth=int(depth), random_state=42)


# Lecture 1: depth sweep on one split
depths = np.arange(1, 21)
fitted = [tree(d).fit(X_train, y_train) for d in depths]
train_accs = np.array([m.score(X_train, y_train) for m in fitted])
val_accs   = np.array([m.score(X_val, y_val) for m in fitted])
best_depth = int(depths[np.argmax(val_accs)])

# Lecture 2: three depths, on two PCA values and as learning curves
CONFIGS = [(1, 'UNDERFIT', 'bad'), (5, 'GOOD FIT', 'good'), (50, 'OVERFIT', 'warn')]
pca = PCA(n_components=2, random_state=42)
X_train_2d = pca.fit_transform(X_train)
X_val_2d   = pca.transform(X_val)
X_2d       = np.vstack([X_train_2d, X_val_2d])   # sets the size of the map
xx, yy = np.meshgrid(np.linspace(X_2d[:, 0].min(), X_2d[:, 0].max(), 400),
                     np.linspace(X_2d[:, 1].min(), X_2d[:, 1].max(), 400))
regions, learning = [], []
for d, _, _ in CONFIGS:
    m2 = tree(d).fit(X_train_2d, y_train)
    regions.append((m2.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape), m2.score(X_val_2d, y_val)))
    learning.append(learning_curve(tree(d), X_train, y_train, cv=5, n_jobs=-1,
                                   train_sizes=np.linspace(0.1, 1.0, 10), scoring='accuracy'))

# Lecture 3: one split against 5-fold and 10-fold, and the sweep with 5 folds
single_score = tree(5).fit(X_train_all, y_train_all).score(X_test, y_test)
cv5  = cross_val_score(tree(5), X_train_all, y_train_all, cv=5)
cv10 = cross_val_score(tree(5), X_train_all, y_train_all, cv=10)
ds = np.arange(1, 16)
sweep = [cross_val_score(tree(d), X_train_all, y_train_all, cv=5) for d in ds]
cv_means = np.array([s.mean() for s in sweep])
cv_stds  = np.array([s.std() for s in sweep])
best_cv_depth = int(ds[np.argmax(cv_means)])

# Lecture 4: validation_curve() for the tree and for the forest
param_range = np.arange(1, 21)
tr_scores, va_scores = validation_curve(
    DecisionTreeClassifier(random_state=42), X_train_all, y_train_all,
    param_name='max_depth', param_range=param_range, cv=5, scoring='accuracy')
tr_mean, tr_std = tr_scores.mean(axis=1), tr_scores.std(axis=1)
va_mean, va_std = va_scores.mean(axis=1), va_scores.std(axis=1)
best_vc_depth = int(param_range[np.argmax(va_mean)])

rf_range = [10, 25, 50, 75, 100, 150, 200]
tr_rf, va_rf = validation_curve(
    RandomForestClassifier(random_state=42), X_train_all, y_train_all,
    param_name='n_estimators', param_range=rf_range, cv=5, scoring='accuracy')


def band(ax, x, scores_mean, scores_std, colour):
    ax.fill_between(x, scores_mean - scores_std, scores_mean + scores_std,
                    alpha=0.22, color=colour, linewidth=0)


def best_line(ax, P, depth, label, y):
    ax.axvline(depth, color=P.good, linestyle='--', lw=2, zorder=1.5)
    ax.text(depth + 0.25, y, label, color=P.good, fontsize=11.5, fontweight='bold')


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 1 — Overfitting Demo
# ═════════════════════════════════════════════════════════════════════════════

def viz_three_way_split(P):
    """A bar cut into 60 / 20 / 20."""
    fig = plt.figure(figsize=(6.6, 1.85))
    ax = fig.add_axes([0, 0, 1, 1])
    parts = [(1200, 'Train', '60%', 'fit the model', P.c1),
             (400, 'Validation', '20%', 'tune hyper-\nparameters', P.c2),
             (400, 'Test', '20%', 'final evaluation\nonly', P.c3)]
    start = 0
    for n, name, share, role, colour in parts:
        ax.barh(0, n, left=start, height=1, color=colour, edgecolor=P.card, linewidth=2.5)
        ax.text(start + n / 2, 0.17, f'{name}\n{share}', ha='center', va='center', linespacing=1.35,
                color=on(P, colour), fontsize=11.5, fontweight='bold')
        ax.text(start + n / 2, -0.29, f'{n} samples', ha='center', va='center', color=on(P, colour), fontsize=11)
        ax.text(start + n / 2, -0.62, role, ha='center', va='top', fontsize=11, linespacing=1.3)
        start += n
    ax.set_xlim(0, start)
    ax.set_ylim(-1.12, 0.52)
    ax.axis('off')
    save(fig, "cv_three_way_split", P)


def viz_overfit_curve(P):
    """Train and validation accuracy against the depth."""
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    ax.plot(depths, train_accs, '-o', color=P.c1, lw=2.4, markersize=6, label='Train accuracy')
    ax.plot(depths, val_accs,   '-s', color=P.c2, lw=2.4, markersize=6, label='Validation accuracy')
    best_line(ax, P, best_depth, f'Sweet spot: depth={best_depth}', 0.70)
    gap = train_accs[-1] - val_accs[-1]
    ax.annotate('', xy=(20, train_accs[-1] - 0.006), xytext=(20, val_accs[-1] + 0.006),
                arrowprops=dict(arrowstyle='<->', color=P.warn, lw=2, shrinkA=0, shrinkB=0))
    ax.text(19.6, (train_accs[-1] + val_accs[-1]) / 2, f'Overfit\ngap = {gap:.2f}', va='center', ha='right',
            color=P.warn, fontsize=11.5, fontweight='bold')
    ax.set_xlabel('max_depth')
    ax.set_ylabel('Accuracy')
    ax.set_ylim(0.68, 1.02)
    ax.set_xticks(depths)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, "cv_overfit_curve", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 2 — Bias / Variance Tradeoff
# ═════════════════════════════════════════════════════════════════════════════

def viz_decision_boundaries(P):
    """The regions of a tree with depth 1, 5 and 50 on two PCA values."""
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.1))
    for ax, (d, label, meaning), (Z, acc) in zip(axes, CONFIGS, regions):
        ax.contourf(xx, yy, Z, levels=[-0.5, 0.5, 1.5],
                    colors=[P.soft(P.c2, 0.28), P.soft(P.bad, 0.28)])
        for value, colour, marker in ((0, P.c2, 'o'), (1, P.bad, '^')):
            ax.scatter(X_val_2d[y_val == value, 0], X_val_2d[y_val == value, 1],
                       s=9, color=colour, marker=marker, alpha=0.9, edgecolor='none')
        colour = getattr(P, meaning)
        ax.set_title(f'{label}\ndepth={d}', color=colour, fontsize=11.5, pad=6)
        ax.set_xlabel(f'val acc = {acc:.3f}', color=P.text)
        ax.set_xticks([]); ax.set_yticks([])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True); s.set_color(colour); s.set_linewidth(1.6)
    fig.tight_layout(w_pad=0.8)
    fig.legend(handles=[Line2D([], [], marker='o', linestyle='', color=P.c2, label='benign'),
                        Line2D([], [], marker='^', linestyle='', color=P.bad, label='attack')],
               loc='upper center', bbox_to_anchor=(0.5, 0.02), ncol=2, handletextpad=0.2)
    save(fig, "cv_decision_boundaries", P)


def viz_learning_curves(P):
    """Accuracy against the number of training rows, for the same three depths."""
    fig, axes = plt.subplots(1, 3, figsize=(6.6, 3.3), sharey=True)
    for ax, (d, label, meaning), (sizes, tr, va) in zip(axes, CONFIGS, learning):
        for scores, colour, marker, name in ((tr, P.c1, 'o', 'Train'), (va, P.c2, 's', 'Validation')):
            ax.plot(sizes, scores.mean(axis=1), marker=marker, color=colour, markersize=4.5, label=name)
            band(ax, sizes, scores.mean(axis=1), scores.std(axis=1), colour)
        ax.set_title(f'{label}\ndepth={d}', color=getattr(P, meaning), fontsize=11.5, pad=6)
        ax.set_xticks([200, 500, 800])
        ax.set_xlim(50, 1000)
    axes[1].set_xlabel('Training set size (rows)')
    axes[0].set_ylabel('Accuracy')
    fig.tight_layout(w_pad=0.6)
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper center', bbox_to_anchor=(0.5, 0.03), ncol=2)
    save(fig, "cv_learning_curves", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 3 — K-Fold Cross-Validation
# ═════════════════════════════════════════════════════════════════════════════

def viz_kfold_diagram(P):
    """Five rows of five chunks; the test chunk moves one place per row."""
    fig = plt.figure(figsize=(6.6, 3.2))
    ax = fig.add_axes([0, 0, 1, 1])
    for i in range(5):
        for j in range(5):
            colour = P.c2 if j == i else P.soft(P.c1, 0.28)
            ax.add_patch(Rectangle((j + 0.03, 4 - i + 0.08), 0.94, 0.84, facecolor=colour,
                                   edgecolor=P.c2 if j == i else P.c1, linewidth=1.2))
            ax.text(j + 0.5, 4 - i + 0.5, 'TEST' if j == i else 'train', ha='center', va='center',
                    color=on(P, colour), fontsize=11, fontweight='bold' if j == i else 'normal')
        ax.text(-0.12, 4 - i + 0.5, f'Fold {i + 1}', ha='right', va='center', fontsize=11.5, fontweight='bold')
        ax.text(i + 0.5, -0.12, f'Chunk {i + 1}', ha='center', va='top', fontsize=11, color=P.dim)
    ax.set_xlim(-0.75, 5.05)
    ax.set_ylim(-0.5, 5)
    ax.axis('off')
    save(fig, "cv_kfold_diagram", P)


def viz_single_vs_kfold(P):
    """One split against 5-fold and 10-fold, with the score of every fold."""
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    ax.bar([0], [single_score], width=0.6, color=P.soft(P.dim, 0.55))
    ax.text(0, single_score + 0.004, f'{single_score:.3f}', ha='center', va='bottom',
            fontsize=11.5, fontweight='bold')
    for x, scores, colour in ((1, cv5, P.c1), (2, cv10, P.c2)):
        ax.bar([x], [scores.mean()], width=0.6, color=P.soft(colour, 0.55),
               yerr=[scores.std()], capsize=9, error_kw=dict(ecolor=P.text, lw=2, capthick=2, zorder=6))
        ax.scatter(x + np.linspace(-0.27, -0.08, len(scores)), np.sort(scores), s=36, color=P.card, edgecolor=colour,
                   linewidth=1.8, zorder=5)
        ax.text(x, max(scores.max(), scores.mean() + scores.std()) + 0.006,
                f'{scores.mean():.3f} ± {scores.std():.3f}',
                ha='center', va='bottom', fontsize=11.5, fontweight='bold')
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(['Single 80/20 split\none number', '5-fold CV\nmean ± std', '10-fold CV\nmean ± std'],
                       fontsize=11, color=P.text)
    ax.grid(False)
    ax.set_ylabel('Accuracy at depth=5 (axis starts at 0.70)')
    ax.set_ylim(0.7, 0.89)
    ax.legend(handles=[Line2D([], [], marker='o', linestyle='', color=P.card, markeredgecolor=P.dim,
                              markeredgewidth=1.8, markersize=7, label='score of one fold')],
              loc='lower left', bbox_to_anchor=(0, 1.0), handletextpad=0.2)
    save(fig, "cv_single_vs_kfold", P)


def viz_depth_sweep(P):
    """5-fold mean and spread for every depth."""
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(ds, cv_means, '-o', color=P.c1, lw=2.4, markersize=7, label='5-fold CV mean')
    ax.fill_between(ds, cv_means - cv_stds, cv_means + cv_stds, alpha=0.22, color=P.c1,
                    linewidth=0, label='± 1 std')
    best_line(ax, P, best_cv_depth, f'Best depth = {best_cv_depth}', 0.71)
    ax.set_xlabel('max_depth')
    ax.set_ylabel('Accuracy (5-fold CV)')
    ax.set_xticks(ds)
    ax.set_ylim(0.70, 0.87)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, "cv_depth_sweep", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 4 — Validation Curve
# ═════════════════════════════════════════════════════════════════════════════

def train_and_validation(ax, P, bands):
    ax.plot(param_range, tr_mean, '-o', color=P.c1, lw=2.4, label='Train (CV mean)')
    ax.plot(param_range, va_mean, '-s', color=P.c2, lw=2.4, label='Validation (CV mean)')
    if bands:
        band(ax, param_range, tr_mean, tr_std, P.c1)
        band(ax, param_range, va_mean, va_std, P.c2)
    ax.set_xlabel('max_depth')
    ax.set_ylabel('Accuracy')
    ax.set_xticks(param_range)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2)


def viz_validation_curve(P):
    """The output of validation_curve() with bands of one standard deviation."""
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    train_and_validation(ax, P, bands=True)
    best_line(ax, P, best_vc_depth, f'Best depth = {best_vc_depth}', 0.66)
    ax.set_ylim(0.64, 1.02)
    save(fig, "cv_validation_curve", P)


def viz_three_regions(P):
    """The same curves with the three regions behind them."""
    fig, ax = plt.subplots(figsize=(6.6, 4.7))
    train_and_validation(ax, P, bands=False)
    for left, right, colour in ((0.5, 2.5, P.bad), (2.5, 7.5, P.good), (7.5, 20.5, P.warn)):
        ax.axvspan(left, right, color=P.soft(colour, 0.16), linewidth=0, zorder=0)
    top = dict(ha='center', va='top', fontsize=11, fontweight='bold', linespacing=1.35)
    ax.text(1.5, 1.085, 'UNDERFIT (high bias)', color=P.bad, rotation=90, **top)
    ax.text(5.0, 1.085, 'SWEET SPOT', color=P.good, **top)
    ax.text(14.0, 1.085, 'OVERFIT\n(high variance)', color=P.warn, **top)
    ax.set_xlim(0.5, 20.5)
    ax.set_ylim(va_mean.min() - 0.03, 1.095)
    ax.set_yticks([0.75, 0.80, 0.85, 0.90, 0.95, 1.00])
    ax.grid(False, axis='x')
    save(fig, "cv_three_regions", P)


def viz_rf_validation_curve(P):
    """The same tool on the number of trees of a forest."""
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    va = va_rf.mean(axis=1)
    ax.plot(rf_range, tr_rf.mean(axis=1), '-o', color=P.c1, lw=2.4, label='Train')
    ax.plot(rf_range, va, '-s', color=P.c2, lw=2.4, label='Validation')
    band(ax, rf_range, va, va_rf.std(axis=1), P.c2)
    ax.axhline(va[-1], color=P.good, linestyle=':', lw=2)
    ax.text(200, va[-1] + 0.022, f'Plateau ≈ {va[-1]:.3f}', color=P.good, ha='right',
            fontsize=11.5, fontweight='bold')
    ax.set_xlabel('n_estimators')
    ax.set_ylabel('Accuracy')
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2)
    save(fig, "cv_rf_validation_curve", P)


if __name__ == "__main__":
    pictures = [viz_three_way_split, viz_overfit_curve, viz_decision_boundaries, viz_learning_curves,
                viz_kfold_diagram, viz_single_vs_kfold, viz_depth_sweep,
                viz_validation_curve, viz_three_regions, viz_rf_validation_curve]
    for P in each_look():
        for picture in pictures:
            picture(P)
        print(f"  {len(pictures)} overfitting / cross-validation pictures written for the {P.look} look")
    print(f"  best depth (single split):  {best_depth} (val={val_accs.max():.3f})")
    print(f"  best depth (5-fold CV):     {best_cv_depth} ({cv_means.max():.3f})")
    print(f"  best depth (validation_curve): {best_vc_depth} ({va_mean.max():.3f})")
    print(f"  single split vs CV: {single_score:.3f} vs {cv5.mean():.3f} ± {cv5.std():.3f}")
    print(f"  10-fold {cv10.mean():.3f} ± {cv10.std():.3f}, boundaries {[round(r[1], 3) for r in regions]}, "
          f"forest plateau {va_rf.mean(axis=1)[-1]:.3f}")
