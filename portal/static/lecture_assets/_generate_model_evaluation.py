"""
Generate visuals for the five Model Evaluation lectures (Stage 1.5).
    python portal/static/lecture_assets/_generate_model_evaluation.py

Reproduces the lab dataset (10 000 events, 95% benign / 5% attack) and trains
LogisticRegression / DecisionTree / DummyClassifier exactly as the solutions do.

Every picture is written for both looks of the site: "x.png" and "x.dark.png".
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.patheffects import withStroke
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (accuracy_score, confusion_matrix, precision_score, recall_score,
                             f1_score, fbeta_score, roc_curve, roc_auc_score,
                             precision_recall_curve)

from _look import each_look, save

# ── Lab dataset (matches every Stage 1.5 solution file) ───────────────────────
np.random.seed(42)
n_benign, n_attack = 9_500, 500
benign_data = np.column_stack([
    np.random.normal(10, 3, n_benign),
    np.random.normal(5000, 1500, n_benign),
    np.random.poisson(3, n_benign),
])
attack_data = np.column_stack([
    np.random.normal(18, 6, n_attack),
    np.random.normal(2800, 1200, n_attack),
    np.random.poisson(8, n_attack),
])
X = np.vstack([benign_data, attack_data])
y = np.array([0] * n_benign + [1] * n_attack)
# 20 labels are wrong, as in real alert data: 10 benign events logged as attack, 10 attacks as benign
y[:10] = 1
y[-10:] = 0
idx = np.random.permutation(len(y))
X, y = X[idx], y[idx]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)

dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
lr    = LogisticRegression(max_iter=1000, random_state=42).fit(X_tr_sc, y_train)
dt    = DecisionTreeClassifier(max_depth=5, random_state=42).fit(X_train, y_train)

dummy_pred  = dummy.predict(X_test)
lr_pred     = lr.predict(X_te_sc)
dt_pred     = dt.predict(X_test)
lr_proba    = lr.predict_proba(X_te_sc)[:, 1]
dt_proba    = dt.predict_proba(X_test)[:, 1]
dummy_proba = np.zeros(len(y_test))


cm = confusion_matrix(y_test, lr_pred)   # rows actual, cols predicted
TN, FP, FN, TP = (int(v) for v in cm.ravel())


def legend_above(ax, **kwargs):
    """The legend in one row above the plot, never on top of the data."""
    opts = dict(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=11.5,
                handlelength=1.6, columnspacing=1.8)
    opts.update(kwargs)
    ax.legend(**opts)


def grouped_bars(ax, P, names, series, width=0.35):
    """Two bars per model with the value on top."""
    xpos = np.arange(len(names))
    for k, (label, values, tone) in enumerate(series):
        x = xpos + (k - 0.5) * width
        ax.bar(x, values, width * 0.94, label=label, color=tone)
        for xi, v in zip(x, values):
            ax.text(xi, v + 0.02, f"{v:.2f}", ha="center", fontsize=12.5, fontweight="bold")
    ax.set_xticks(xpos, names)
    ax.tick_params(axis="x", length=0, labelsize=11.5, labelcolor=P.text)
    ax.grid(axis="x", visible=False)


# ════════════════════════════════════════════════════════════════════════════
# 1.5.1: The Accuracy Trap
# ════════════════════════════════════════════════════════════════════════════
def draw_imbalance(P):
    counts = [n_benign, n_attack]
    fig, ax = plt.subplots(figsize=(6.6, 3.7))
    ax.bar(["benign", "attack"], counts, color=[P.c2, P.bad], width=0.5)
    for k, c in enumerate(counts):
        ax.text(k, c + 200, f"{c:,}  ({c / sum(counts):.0%})", ha="center", fontsize=13,
                fontweight="bold")
    ax.annotate("a model that always\nsays \"benign\" already\nscores 95% accuracy",
                xy=(0.27, 8200), xytext=(0.52, 6700), fontsize=12, color=P.dim, ha="left",
                va="center", arrowprops=dict(arrowstyle="-|>", color=P.dim, lw=1.5))
    ax.set_ylabel("Number of events")
    ax.set_xlim(-0.45, 1.5)
    ax.set_ylim(0, 10800)
    ax.set_yticks([0, 2500, 5000, 7500], ["0", "2,500", "5,000", "7,500"])
    ax.tick_params(axis="x", length=0, labelsize=12.5, labelcolor=P.text)
    ax.grid(axis="x", visible=False)
    save(fig, "me_imbalance_bar", P)


def draw_dummy_vs_lr(P):
    preds = [dummy_pred, lr_pred]
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    grouped_bars(ax, P, ["DummyClassifier\n(always benign)", "LogisticRegression"], [
        ("accuracy", [accuracy_score(y_test, p) for p in preds], P.c2),
        ("attack-class recall", [recall_score(y_test, p) for p in preds], P.c3)])
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, 0.25, 0.5, 0.75])
    ax.set_ylabel("score")
    legend_above(ax, ncol=2)
    save(fig, "me_dummy_vs_lr", P)


# ════════════════════════════════════════════════════════════════════════════
# 1.5.2: Confusion Matrix
# ════════════════════════════════════════════════════════════════════════════
def draw_heatmap(P):
    norm = cm / cm.max()
    labels = [["TN", "FP"], ["FN", "TP"]]
    notes = [["benign, ignored", "false alarm"], ["MISSED ATTACK", "attack caught"]]
    fig, ax = plt.subplots(figsize=(6.0, 4.4))
    ax.imshow(norm, cmap=P.cmap(), vmin=0, vmax=1, aspect="auto")
    ax.grid(False)
    for i in range(2):
        for j in range(2):
            colour = P.card if norm[i, j] > 0.5 else P.text
            ax.text(j, i - 0.1, f"{labels[i][j]} = {cm[i, j]:,}", ha="center", va="center",
                    fontsize=17, fontweight="bold", color=colour)
            ax.text(j, i + 0.17, notes[i][j], ha="center", va="center", fontsize=12, color=colour)
    ax.set_xticks([0, 1], ["predicted: benign", "predicted: attack"])
    ax.set_yticks([0, 1], ["actual: benign", "actual: attack"])
    ax.tick_params(length=0, labelsize=11, labelcolor=P.text)
    for spine in ax.spines.values():
        spine.set_visible(True)
    ax.axhline(0.5, color=P.line_strong, linewidth=0.9)
    ax.axvline(0.5, color=P.line_strong, linewidth=0.9)
    save(fig, "me_confusion_heatmap", P)


def draw_zones(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.5))
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_xlim(0, 6.6)
    ax.set_ylim(0, 4.5)
    ax.axis("off")
    x0, y0, w, h, gap = 0.95, 0.12, 1.9, 1.42, 0.10

    cells = [(0, 1, "TN", TN, "benign, ignored", P.c2, P.info),
             (1, 1, "FP", FP, "false alarm", P.warn, P.warn),
             (0, 0, "FN", FN, "missed attack", P.bad, P.bad),
             (1, 0, "TP", TP, "attack caught", P.good, P.good)]
    for cx, cy, name, val, note, tone, ink in cells:
        x, y_ = x0 + cx * (w + gap), y0 + cy * (h + gap)
        ax.add_patch(Rectangle((x + 0.05, y_ + 0.05), w - 0.1, h - 0.1,
                               facecolor=P.soft(tone, 0.18), edgecolor="none"))
        mid = x + w / 2
        ax.text(mid, y_ + h * 0.74, name, ha="center", va="center", fontsize=14, fontweight="bold")
        ax.text(mid, y_ + h * 0.48, f"{val:,}", ha="center", va="center", fontsize=18,
                fontweight="bold", color=ink)
        ax.text(mid, y_ + h * 0.22, note, ha="center", va="center", fontsize=11, color=P.text)

    for cy, name in [(1, "actual\nbenign"), (0, "actual\nattack")]:
        ax.text(x0 - 0.12, y0 + cy * (h + gap) + h / 2, name, ha="right", va="center",
                fontsize=11.5, fontweight="bold")
    top = y0 + 2 * h + gap
    for cx, name in [(0, "predicted benign"), (1, "predicted attack")]:
        ax.text(x0 + cx * (w + gap) + w / 2, top + 0.2, name, ha="center", va="center",
                fontsize=11.5, fontweight="bold")

    # Recall = the row of the actual attacks, precision = the column of the alerts
    ax.add_patch(Rectangle((x0, y0), 2 * w + gap, h, fill=False, edgecolor=P.c3,
                           linewidth=2.6, linestyle="--"))
    ax.add_patch(Rectangle((x0 + w + gap - 0.05, y0 - 0.06), w + 0.1, 2 * h + gap + 0.12,
                           fill=False, edgecolor=P.c1, linewidth=2.6, linestyle="--"))
    x_note = x0 + 2 * w + gap + 0.16
    ax.text(x_note, y0 + h * 0.78, "Recall", fontsize=14, color=P.c3, fontweight="bold", va="center")
    ax.text(x_note, y0 + h * 0.36, "TP / (TP+FN)\nreal attacks:\nhow many\ncaught?", fontsize=11,
            va="center", linespacing=1.3)
    ax.text(x0 + w + gap + w / 2, top + 0.95, "Precision", fontsize=14, color=P.c1,
            fontweight="bold", ha="center", va="center")
    ax.text(x0 + w + gap + w / 2, top + 0.62, "TP / (TP+FP)   alerts: how many real?", fontsize=11,
            ha="center", va="center")
    save(fig, "me_metric_zones", P)


# ════════════════════════════════════════════════════════════════════════════
# 1.5.3: Precision, Recall, F1
# ════════════════════════════════════════════════════════════════════════════
prec_curve, rec_curve, thr_curve = precision_recall_curve(y_test, lr_proba)
# precision_recall_curve returns one extra precision/recall, drop last
prec_curve = prec_curve[:-1]
rec_curve  = rec_curve[:-1]
f1_curve   = 2 * prec_curve * rec_curve / (prec_curve + rec_curve + 1e-12)
best_thr = thr_curve[int(np.argmax(f1_curve))]


def draw_pr_tradeoff(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    ax.axvline(best_thr, color=P.c4, lw=2)
    ax.axvline(0.5, color=P.dim, lw=1.6, ls=":")
    ax.plot(thr_curve, prec_curve, color=P.c1, lw=2.6, label="precision")
    ax.plot(thr_curve, rec_curve, color=P.c3, lw=2.6, label="recall")
    ax.plot(thr_curve, f1_curve, color=P.c2, lw=2.4, ls="--", label="F1")
    ax.text(best_thr - 0.015, 0.2, f"best F1\nat {best_thr:.3f}", color=P.warn, fontsize=12,
            fontweight="bold", ha="right", va="center")
    ax.text(0.515, 0.2, "default\n0.5", color=P.dim, fontsize=12, va="center")
    ax.set_xlim(0.05, 0.95)
    ax.set_ylim(0, 1.03)
    ax.set_xlabel("decision threshold")
    ax.set_ylabel("score on the attack class")
    legend_above(ax, fontsize=12)
    save(fig, "me_pr_tradeoff", P)


def draw_f1_f2(P):
    preds = [dummy_pred, lr_pred, dt_pred]
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    grouped_bars(ax, P, ["Dummy\nClassifier", "Logistic\nRegression", "Decision\nTree"], [
        ("F1 (balanced)", [f1_score(y_test, p, zero_division=0) for p in preds], P.c2),
        ("F2 (recall counts more)", [fbeta_score(y_test, p, beta=2, zero_division=0)
                                     for p in preds], P.c3)], width=0.4)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("score on the attack class")
    legend_above(ax, ncol=2)
    save(fig, "me_f1_f2_compare", P)


# ════════════════════════════════════════════════════════════════════════════
# 1.5.4: ROC and AUC
# ════════════════════════════════════════════════════════════════════════════
auc_lr    = roc_auc_score(y_test, lr_proba)
auc_dt    = roc_auc_score(y_test, dt_proba)
auc_dummy = roc_auc_score(y_test, dummy_proba)
fpr_05, tpr_05 = FP / (FP + TN), TP / (TP + FN)   # the default threshold, 0.5


def roc_axes(ax):
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.03)
    ax.set_xlabel("false positive rate  =  FP / (FP + TN)")
    ax.set_ylabel("true positive rate  =  recall")


def draw_roc(P):
    fpr, tpr, _ = roc_curve(y_test, lr_proba)
    fig, ax = plt.subplots(figsize=(6.6, 4.9))
    ax.fill_between(fpr, tpr, color=P.soft(P.c2, 0.14), linewidth=0, zorder=0)
    ax.plot([0, 1], [0, 1], "--", color=P.dim, lw=1.8)
    ax.plot(fpr, tpr, color=P.c2, lw=2.8)
    ax.plot(0, 1, "*", color=P.good, markersize=17, zorder=6, clip_on=False)
    ax.text(0.17, 0.885, "★ perfect classifier", fontsize=11.5,
            color=P.good, fontweight="bold", va="center")
    ax.plot(fpr_05, tpr_05, "o", color=P.seal, markersize=12, markeredgecolor=P.card, zorder=5)
    ax.annotate(f"threshold = 0.5\nFPR {fpr_05:.3f}\nTPR {tpr_05:.3f}", xy=(fpr_05, tpr_05),
                xytext=(0.17, 0.60), fontsize=12, color=P.seal, fontweight="bold", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P.seal, lw=1.8, shrinkB=7))
    ax.text(0.62, 0.36, f"AUC = {auc_lr:.3f}\n(shaded area)", fontsize=14, color=P.info,
            fontweight="bold", va="center")
    ax.text(0.62, 0.12, "dashed: random\nAUC = 0.500", fontsize=11.5, color=P.dim, va="center")
    roc_axes(ax)
    save(fig, "me_roc_single", P)


def draw_roc_compare(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.9))
    for name, scores, auc, tone, style in [
        ("DummyClassifier", dummy_proba, auc_dummy, P.faint, "-"),
        ("DecisionTree", dt_proba, auc_dt, P.c1, "-"),
        ("LogisticRegression", lr_proba, auc_lr, P.c2, "-"),
    ]:
        fpr, tpr, _ = roc_curve(y_test, scores)
        ax.plot(fpr, tpr, style, lw=5 if name.startswith("Dummy") else 2.8, color=tone,
                alpha=0.55 if name.startswith("Dummy") else 1, label=f"{name}: AUC {auc:.3f}")
    ax.plot([0, 1], [0, 1], "--", color=P.text, lw=1.5, label="random")
    roc_axes(ax)
    ax.legend(loc="lower right", fontsize=12)
    save(fig, "me_roc_compare", P)


# ════════════════════════════════════════════════════════════════════════════
# 1.5.5: Threshold Tuning
# ════════════════════════════════════════════════════════════════════════════
n_test_attacks = int((y_test == 1).sum())


def metrics_for(pred):
    tp = int(((pred == 1) & (y_test == 1)).sum())
    fp = int(((pred == 1) & (y_test == 0)).sum())
    fn = int(((pred == 0) & (y_test == 1)).sum())
    return dict(tp=tp, fp=fp, fn=fn,
                precision=tp / max(tp + fp, 1),
                recall=tp / max(tp + fn, 1),
                alerts=tp + fp)


def draw_threshold_table(P):
    sample_thr = [0.05, 0.20, 0.30, 0.50, 0.70, 0.90]
    rows = [metrics_for((lr_proba >= t).astype(int)) for t in sample_thr]
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    xpos = np.arange(len(sample_thr))
    w = 0.3
    for k, (key, label, tone) in enumerate([("alerts", "all alerts", P.faint),
                                            ("tp", "attacks caught", P.good),
                                            ("fp", "false alarms", P.c4)]):
        x = xpos + (k - 1) * w
        ax.bar(x, [r[key] for r in rows], w * 0.92, color=tone, label=label)
        for xi, r in zip(x, rows):
            ax.text(xi, r[key] + 3, str(r[key]), ha="center", fontsize=10.5,
                    path_effects=[withStroke(linewidth=3.5, foreground=P.card)])
    ax.axhline(n_test_attacks, color=P.bad, ls="--", lw=1.8)
    ax.text(5.48, n_test_attacks + 21, f"{n_test_attacks} real attacks in the test set",
            color=P.bad, fontsize=12, ha="right", va="center", fontweight="bold")
    ax.set_xticks(xpos, [f"{t:.2f}" for t in sample_thr])
    ax.set_xlim(-0.52, 5.52)
    ax.set_ylim(0, 220)
    ax.set_xlabel("decision threshold")
    ax.set_ylabel("count (2,000 test events)")
    ax.tick_params(axis="x", length=0, labelsize=11.5, labelcolor=P.text)
    ax.grid(axis="x", visible=False)
    legend_above(ax)
    save(fig, "me_threshold_table", P)


# Find Scenario A (recall>=0.95) and Scenario B (precision>=0.95)
def find_scenario_a(probs, y_true):
    for t in np.arange(0.9, 0.0, -0.01):
        pred = (probs >= t).astype(int)
        if recall_score(y_true, pred) >= 0.95:
            return t, pred
    return 0.5, (probs >= 0.5).astype(int)


def find_scenario_b(probs, y_true):
    for t in np.arange(0.0, 0.95, 0.01):
        pred = (probs >= t).astype(int)
        if precision_score(y_true, pred, zero_division=0) >= 0.95:
            return t, pred
    return 0.5, (probs >= 0.5).astype(int)


t_a, pred_a = find_scenario_a(lr_proba, y_test)
t_b, pred_b = find_scenario_b(lr_proba, y_test)
ma = metrics_for(pred_a)
mb = metrics_for(pred_b)


def draw_scenarios(P):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.9), sharey=True, gridspec_kw=dict(wspace=0.08))
    for ax, m, title in [(axes[0], ma, f"A · catch every attack\nthreshold {t_a:.2f}"),
                         (axes[1], mb, f"B · trusted alerts only\nthreshold {t_b:.2f}")]:
        vals = [m["alerts"], m["tp"], m["fp"], m["fn"]]
        ax.bar(range(4), vals, color=[P.faint, P.good, P.c4, P.bad], width=0.74)
        for k, v in enumerate(vals):
            ax.text(k, v + 3, str(v), ha="center", fontsize=13.5, fontweight="bold")
        ax.set_xticks(range(4), ["all\nalerts", "attacks\ncaught", "false\nalarms", "attacks\nmissed"])
        ax.tick_params(axis="x", length=0, labelsize=10.5, labelcolor=P.text)
        ax.set_ylim(0, 225)
        ax.set_title(title)
        ax.set_xlabel(f"precision {m['precision']:.3f}  ·  recall {m['recall']:.3f}",
                      fontsize=11.5, labelpad=9)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("test events")
    save(fig, "me_scenario_compare", P)


for P in each_look():
    draw_imbalance(P)
    draw_dummy_vs_lr(P)
    draw_heatmap(P)
    draw_zones(P)
    draw_pr_tradeoff(P)
    draw_f1_f2(P)
    draw_roc(P)
    draw_roc_compare(P)
    draw_threshold_table(P)
    draw_scenarios(P)

print("Generated 10 model-evaluation visuals in both looks")
print(f"  Scenario A: t={t_a:.2f}  prec={ma['precision']:.3f}  rec={ma['recall']:.3f}  alerts={ma['alerts']}")
print(f"  Scenario B: t={t_b:.2f}  prec={mb['precision']:.3f}  rec={mb['recall']:.3f}  alerts={mb['alerts']}")
print(f"  LR confusion: TN={TN} FP={FP} FN={FN} TP={TP}")
print(f"  AUCs: dummy={auc_dummy:.3f}  lr={auc_lr:.3f}  dt={auc_dt:.3f}")
print(f"  PR-curve max F1 threshold = {best_thr:.3f}")
