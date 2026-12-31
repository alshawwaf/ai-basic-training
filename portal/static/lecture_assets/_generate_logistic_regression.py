"""
Generate visuals for the four Logistic Regression lectures (Stage 1.3).
    python portal/static/lecture_assets/_generate_logistic_regression.py

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    confusion_matrix, precision_score, recall_score, f1_score,
    precision_recall_curve,
)

from _look import each_look, save


# ── Build the lab dataset (matches solution_feature_engineering_urls.py) ──
np.random.seed(42)
n = 1000
half = n // 2

legit = pd.DataFrame({
    'url_length':     np.random.normal(50, 15, half).clip(10, 100).astype(int),
    'num_dots':       np.random.poisson(2.1, half),
    'has_at_symbol':  (np.random.rand(half) < 0.05).astype(int),
    'uses_https':     (np.random.rand(half) < 0.82).astype(int),
    'num_subdomains': np.random.poisson(0.8, half),
    'has_ip_address': (np.random.rand(half) < 0.02).astype(int),
    'num_hyphens':    np.random.poisson(0.4, half),
    'path_length':    np.random.normal(18, 10, half).clip(0, 60).astype(int),
    'is_phishing':    0,
})
phish = pd.DataFrame({
    'url_length':     np.random.normal(80, 25, half).clip(30, 250).astype(int),
    'num_dots':       np.random.poisson(3.8, half),
    'has_at_symbol':  (np.random.rand(half) < 0.20).astype(int),
    'uses_https':     (np.random.rand(half) < 0.61).astype(int),
    'num_subdomains': np.random.poisson(1.8, half),
    'has_ip_address': (np.random.rand(half) < 0.12).astype(int),
    'num_hyphens':    np.random.poisson(1.4, half),
    'path_length':    np.random.normal(35, 18, half).clip(0, 150).astype(int),
    'is_phishing':    1,
})
df = pd.concat([legit, phish], ignore_index=True).sample(frac=1, random_state=42)

FEATURES = ['url_length', 'num_dots', 'has_at_symbol', 'uses_https',
            'num_subdomains', 'has_ip_address', 'num_hyphens', 'path_length']
X = df[FEATURES].values
y = df['is_phishing'].values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler().fit(X_train)
X_train_s = scaler.transform(X_train)
X_test_s = scaler.transform(X_test)

model = LogisticRegression(max_iter=1000).fit(X_train_s, y_train)


y_pred = model.predict(X_test_s)
probs = model.predict_proba(X_test_s)[:, 1]

# Same data as lab 1 (solution_from_regression_to_classification.py)
np.random.seed(42)
short_lengths = np.random.normal(50, 15, 50).clip(10, 100)
long_lengths = np.random.normal(80, 25, 50).clip(30, 250)
lab1_labels = np.array([0] * 50 + [1] * 50)
lab1_x = np.concatenate([short_lengths, long_lengths]).reshape(-1, 1)
linreg = LinearRegression().fit(lab1_x, lab1_labels)


def legend_above(ax, **kwargs):
    """The legend in one row above the plot, never on top of the data."""
    opts = dict(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=11,
                handlelength=1.6, columnspacing=1.6)
    opts.update(kwargs)
    ax.legend(**opts)


# ── 1. Linear regression fails for classification ─────────────────────────
def draw_linear_fails(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    xline = np.linspace(0, 150, 400)
    yline = linreg.predict(xline.reshape(-1, 1))
    ax.axhspan(0, 1, color=P.soft(P.good, 0.08), zorder=0)
    ax.axhline(0, color=P.dim, linewidth=1)
    ax.axhline(1, color=P.dim, linewidth=1)
    ax.fill_between(xline, yline, 0, where=yline < 0, color=P.soft(P.bad, 0.40), linewidth=0)
    ax.fill_between(xline, yline, 1, where=yline > 1, color=P.soft(P.bad, 0.40), linewidth=0)
    ax.scatter(lab1_x[lab1_labels == 0], lab1_labels[lab1_labels == 0], color=P.c2, s=55,
               alpha=0.75, edgecolor=P.card, linewidth=0.8, label="legitimate (0)", zorder=4)
    ax.scatter(lab1_x[lab1_labels == 1], lab1_labels[lab1_labels == 1], color=P.bad, s=55,
               alpha=0.75, marker="D", edgecolor=P.card, linewidth=0.8, label="phishing (1)",
               zorder=4)
    ax.plot(xline, yline, color=P.c1, linewidth=2.8, label="LinearRegression", zorder=3)
    for text, xy, xytext in [("below 0: invalid", (6, -0.17), (45, -0.45)),
                             ("above 1: invalid", (133, 1.19), (98, 1.45))]:
        ax.annotate(text, xy=xy, xytext=xytext, ha="center", va="center", fontsize=12.5,
                    color=P.bad, fontweight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=P.bad, lw=1.6))
    ax.set_xlabel("url_length")
    ax.set_ylabel("predicted label")
    ax.set_xlim(-2, 152)
    ax.set_ylim(-0.65, 1.8)
    ax.set_yticks([0, 0.5, 1])
    legend_above(ax)
    save(fig, "logreg_linear_fails", P)


# ── 2. The sigmoid curve ──────────────────────────────────────────────────
def draw_sigmoid(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    z = np.linspace(-8, 8, 400)
    ax.axvspan(-8, 0, color=P.soft(P.c2, 0.12), zorder=0, linewidth=0)
    ax.axvspan(0, 8, color=P.soft(P.bad, 0.12), zorder=0, linewidth=0)
    ax.axhline(0.5, color=P.dim, linestyle="--", linewidth=1.3)
    ax.axvline(0, color=P.dim, linestyle="--", linewidth=1.3)
    ax.plot(z, 1 / (1 + np.exp(-z)), color=P.c2, linewidth=3.2, zorder=3)
    shift = {-5: (0, 0.06, "center"), -2: (-0.35, 0.04, "right"), 0: (-0.35, 0.05, "right"),
             2: (0.4, -0.07, "left"), 5: (0, 0.05, "center")}
    for zi, (dx, dy, ha) in shift.items():
        p = 1 / (1 + np.exp(-zi))
        ax.plot(zi, p, "o", color=P.c1, markersize=10, markeredgecolor=P.card, zorder=5)
        ax.text(zi + dx, p + dy, f"{p:.2f}", ha=ha, fontsize=12, color=P.c1, fontweight="bold")
    ax.text(-5.2, 0.78, "predict\nlegitimate (0)", ha="center", va="center", fontsize=12.5,
            color=P.info, fontweight="bold")
    ax.text(5.2, 0.25, "predict\nphishing (1)", ha="center", va="center", fontsize=12.5,
            color=P.bad, fontweight="bold")
    ax.text(-7.8, 0.515, "threshold = 0.5", fontsize=10.5, color=P.dim)
    ax.set_xlabel("z  (linear score = w·x + b)")
    ax.set_ylabel("σ(z)  (probability)")
    ax.set_xlim(-8, 8)
    ax.set_ylim(-0.03, 1.12)
    ax.grid(False)
    save(fig, "logreg_sigmoid", P)


# ── 3. Class balance bar (50/50) ──────────────────────────────────────────
def draw_balance(P):
    counts = df['is_phishing'].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    ax.bar(["legitimate", "phishing"], counts.values, color=[P.c2, P.bad], width=0.5)
    for i, v in enumerate(counts.values):
        ax.text(i, v + 10, f"{v}  ({v / counts.sum():.0%})", ha="center", fontsize=12.5,
                fontweight="bold")
    ax.set_ylabel("rows")
    ax.set_ylim(0, 580)
    ax.set_yticks([0, 100, 200, 300, 400])
    ax.tick_params(axis="x", labelsize=12, labelcolor=P.text, length=0)
    ax.grid(axis="x", visible=False)
    save(fig, "logreg_class_balance", P)


# ── 4. Feature distribution histograms ────────────────────────────────────
def draw_distributions(P):
    fig, axes = plt.subplots(2, 2, figsize=(6.6, 5.0), gridspec_kw=dict(hspace=0.42, wspace=0.24))
    for ax, feat in zip(axes.flat, ['url_length', 'num_dots', 'num_subdomains', 'path_length']):
        for cls, tone in [(0, P.c2), (1, P.bad)]:
            ax.hist(df[df['is_phishing'] == cls][feat], bins=20, alpha=0.6, color=tone,
                    edgecolor=P.card, linewidth=0.3)
        ax.set_title(feat, family="monospace", fontsize=12, pad=6)
    fig.legend(handles=[Patch(facecolor=P.c2, alpha=0.75, label="legitimate"),
                        Patch(facecolor=P.bad, alpha=0.75, label="phishing")],
               loc="lower center", bbox_to_anchor=(0.5, 0.94), ncol=2, fontsize=12)
    save(fig, "logreg_feature_distributions", P)


# ── 5. Confusion matrix on the trained model ──────────────────────────────
def draw_confusion(P):
    cm = confusion_matrix(y_test, y_pred)
    TN, FP, FN, TP = cm.ravel()
    fig, ax = plt.subplots(figsize=(6.0, 4.4))
    ax.imshow(cm, cmap=P.cmap(), vmin=0, aspect="auto")
    ax.grid(False)
    ax.set_xticks([0, 1], ["predicted: legit", "predicted: phishing"])
    ax.set_yticks([0, 1], ["actual: legit", "actual: phishing"])
    ax.tick_params(length=0, labelsize=11, labelcolor=P.text)
    for spine in ax.spines.values():
        spine.set_visible(True)
    ax.axhline(0.5, color=P.line_strong, linewidth=0.9)
    ax.axvline(0.5, color=P.line_strong, linewidth=0.9)
    for (i, j), name in {(0, 0): "TN", (0, 1): "FP", (1, 0): "FN", (1, 1): "TP"}.items():
        colour = P.card if cm[i, j] > cm.max() * 0.55 else P.text
        if name == "FN":
            colour = P.bad
        ax.text(j, i, f"{name}\n{cm[i, j]}", ha="center", va="center", fontsize=17,
                color=colour, fontweight="bold")
    ax.add_patch(plt.Rectangle((-0.485, 0.515), 0.97, 0.97, fill=False, edgecolor=P.bad,
                               linewidth=3, zorder=5))
    ax.text(0, 1.36, "missed phishing", ha="center", va="center", fontsize=11,
            color=P.bad, fontweight="bold")
    ax.set_title(f"accuracy {(TP + TN) / cm.sum():.3f}   ·   recall {TP / (TP + FN):.2f}"
                 f"   ·   precision {TP / (TP + FP):.2f}", x=0.4)
    save(fig, "logreg_confusion_matrix", P)


# ── 6. Coefficients bar chart ─────────────────────────────────────────────
def draw_coefficients(P):
    coefs = model.coef_[0]
    order = np.argsort(coefs)
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    ax.barh([FEATURES[i] for i in order], coefs[order], height=0.66,
            color=[P.bad if c > 0 else P.c2 for c in coefs[order]])
    ax.axvline(0, color=P.dim, linewidth=1.2)
    for k, c in enumerate(coefs[order]):
        ax.text(c + (0.03 if c > 0 else -0.03), k, f"{c:+.2f}", va="center",
                ha="left" if c > 0 else "right", fontsize=11)
    ax.set_xlabel("coefficient (sign = direction, size = strength)")
    ax.set_xlim(coefs.min() - 0.32, coefs.max() + 0.28)
    ax.tick_params(axis="y", length=0, labelcolor=P.text, labelsize=11)
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Patch(facecolor=P.bad, label="toward phishing"),
                       Patch(facecolor=P.c2, label="toward legitimate")],
              loc="lower right", fontsize=11.5)
    save(fig, "logreg_coefficients", P)


# ── 7. Probability histogram split by true class ──────────────────────────
def draw_proba(P):
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    ax.hist(probs[y_test == 0], bins=25, alpha=0.62, color=P.c2, edgecolor=P.card,
            linewidth=0.4, label="actual legitimate")
    ax.hist(probs[y_test == 1], bins=25, alpha=0.62, color=P.bad, edgecolor=P.card,
            linewidth=0.4, label="actual phishing")
    ax.axvline(0.5, color=P.text, linestyle="--", linewidth=2)
    ax.text(0.515, ax.get_ylim()[1] * 0.93, "default\nthreshold = 0.5", va="top", fontsize=11.5)
    ax.set_xlabel("predicted probability of phishing")
    ax.set_ylabel("count")
    legend_above(ax, ncol=2)
    save(fig, "logreg_proba_hist", P)


# ── 8. Threshold sweep: precision/recall vs threshold ─────────────────────
thresholds = np.linspace(0.05, 0.95, 19)
sweep = {"precision": [], "recall": [], "F1": []}
for t in thresholds:
    pred = (probs >= t).astype(int)
    sweep["precision"].append(precision_score(y_test, pred, zero_division=0))
    sweep["recall"].append(recall_score(y_test, pred, zero_division=0))
    sweep["F1"].append(f1_score(y_test, pred, zero_division=0))


def draw_sweep(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for (name, values), tone, marker in zip(sweep.items(), [P.c2, P.c3, P.c1], "osD"):
        ax.plot(thresholds, values, "-", marker=marker, color=tone, linewidth=2.2,
                markersize=6, label=name)
    ax.axvline(0.5, color=P.dim, linestyle="--", linewidth=1.5)
    ax.text(0.51, 0.06, "default 0.5", fontsize=11.5, color=P.dim)
    ax.set_xlabel("threshold")
    ax.set_ylabel("score")
    ax.set_ylim(0, 1.05)
    legend_above(ax, fontsize=12)
    save(fig, "logreg_threshold_sweep", P)


# ── 9. Precision-Recall curve with operating point ───────────────────────
def draw_pr_curve(P):
    prec, rec, thr = precision_recall_curve(y_test, probs)
    # first curve point whose threshold is at least 0.5 = the default rule
    k = int(np.argmax(thr >= 0.5))
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    ax.fill_between(rec, 0, prec, color=P.soft(P.c2, 0.12), linewidth=0, zorder=0)
    ax.plot(rec, prec, color=P.c2, linewidth=2.8)
    ax.plot(rec[k], prec[k], "o", color=P.seal, markersize=13, markeredgecolor=P.card, zorder=5)
    ax.annotate("threshold = 0.5", xy=(rec[k], prec[k]), xytext=(rec[k] - 0.25, prec[k] - 0.22),
                ha="center", va="center", fontsize=13, color=P.seal, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=P.seal, lw=1.8, shrinkB=7))
    ax.set_xlabel("recall")
    ax.set_ylabel("precision")
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.05)
    save(fig, "logreg_pr_curve", P)


for P in each_look():
    draw_linear_fails(P)
    draw_sigmoid(P)
    draw_balance(P)
    draw_distributions(P)
    draw_confusion(P)
    draw_coefficients(P)
    draw_proba(P)
    draw_sweep(P)
    draw_pr_curve(P)

print("Wrote 9 logistic-regression images in both looks")
