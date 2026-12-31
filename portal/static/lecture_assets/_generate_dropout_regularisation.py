"""
Generate visuals for the four Dropout / Regularisation lectures (Stage 3.2).
    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_dropout_regularisation.py

Reproduces the imbalanced dataset (2000 samples, 10 features) used by every
Stage 3.2 solution_*.py file and trains the same 3 × Dense(256)
networks (baseline, dropout, batchnorm, batchnorm+dropout, early stopping)
once, so the curves match what learners see when they run the labs. Then it
draws every picture for the light and for the dark look (see _look.py).
"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
import warnings
warnings.filterwarnings("ignore")

from types import SimpleNamespace
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

from _look import each_look, save

WIDTH = 6.6      # inches: with the dpi of _look.py this is the 920 px of the page


# ── Drawing helpers (on a canvas one unit is one inch) ────────────────────────
def canvas(height):
    fig = plt.figure(figsize=(WIDTH, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH); ax.set_ylim(0, height); ax.axis("off")
    return fig, ax


def box(ax, P, x, y, w, h, label, colour, size=10):
    """A softly filled box with its middle at x, y."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor=P.soft(colour, 0.20), edgecolor=colour, lw=1.6))
    if label:
        ax.text(x, y, label, ha="center", va="center", fontsize=size,
                fontweight="bold", color=P.text, linespacing=1.35)


def arrow(ax, P, start, end, colour=None, lw=1.6, **more):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="->", color=colour or P.dim, lw=lw,
                                shrinkA=1, shrinkB=1, mutation_scale=12, **more))


def finish(fig, stem, P):
    print(f"  wrote {save(fig, stem, P, bbox_inches=None).name}")


# ── Train all the networks once, draw twice ───────────────────────────────────
def compute():
    from sklearn.datasets import make_classification
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    import tensorflow as tf
    from tensorflow import keras
    layers = keras.layers

    tf.config.experimental.enable_op_determinism()   # same run, same numbers

    # the lab dataset (same as every Stage 3.2 solution)
    keras.utils.set_random_seed(42)
    X, y = make_classification(
        n_samples=2000, n_features=10, n_informative=6,
        weights=[0.9, 0.1], flip_y=0.05, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    X_train_s = StandardScaler().fit_transform(X_train)
    input_dim = X_train_s.shape[1]

    def build(batchnorm=False, rate=None):
        """3 × Dense(256), each followed by BatchNorm and/or Dropout, then the sigmoid."""
        parts = []
        for i in range(3):
            shape = dict(input_shape=(input_dim,)) if i == 0 else {}
            parts.append(layers.Dense(256, activation='relu', **shape))
            if batchnorm:
                parts.append(layers.BatchNormalization())
            if rate is not None:
                parts.append(layers.Dropout(rate))
        return keras.Sequential(parts + [layers.Dense(1, activation='sigmoid')])

    def fit(epochs=50, callbacks=None, **kind):
        keras.utils.set_random_seed(42)
        model = build(**kind)
        model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
        h = model.fit(X_train_s, y_train, epochs=epochs, batch_size=32,
                      validation_split=0.2, callbacks=callbacks, verbose=0)
        return model, dict(h.history)

    R = SimpleNamespace()
    print("\n  training baseline (no regularisation, 50 epochs) ...")
    m_base, R.base = fit()
    R.n_params, R.n_train = m_base.count_params(), int(len(X_train_s) * 0.8)
    print("  training Dropout(0.3) ...")
    _, R.drop = fit(rate=0.3)
    print("  training rates 0.1 / 0.3 / 0.5 ...")
    R.rates = {r: fit(rate=r)[1]['val_loss'][-1] for r in [0.1, 0.3, 0.5]}
    print("  training BatchNorm ...")
    _, R.bn = fit(batchnorm=True)
    print("  training BatchNorm + Dropout combined ...")
    _, R.combined = fit(batchnorm=True, rate=0.3)
    print("  training with EarlyStopping(patience=5) ...")
    stop = keras.callbacks.EarlyStopping(
        monitor='val_loss', patience=5, restore_best_weights=True, verbose=0)
    _, R.es = fit(rate=0.3, epochs=200, callbacks=[stop])

    print(f"  baseline:        train={R.base['accuracy'][-1]:.3f}, val={R.base['val_accuracy'][-1]:.3f}")
    print(f"  dropout(0.3):    val_loss {R.base['val_loss'][-1]:.3f} -> {R.drop['val_loss'][-1]:.3f}")
    print(f"  rates 0.1/0.3/0.5 val_loss: {[f'{v:.3f}' for v in R.rates.values()]}")
    print(f"  batchnorm:       val_loss = {R.bn['val_loss'][-1]:.3f}")
    print(f"  combined BN+DO:  val_acc = {R.combined['val_accuracy'][-1]:.3f}")
    print(f"  early stopping:  ran {len(R.es['loss'])}/200 epochs, "
          f"best @ {int(np.argmin(R.es['val_loss'])) + 1}")
    return R


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 1 — Demonstrate Overfitting
# ═════════════════════════════════════════════════════════════════════════════

def draw_capacity_vs_data(P, R):
    """134,657 parameters against 1,280 training samples."""
    fig, ax = canvas(2.75)
    box(ax, P, 1.98, 1.70, 3.60, 1.86, "", P.c1)
    ax.text(1.98, 1.97, f'{R.n_params:,}', ha='center', va='center', fontsize=33, fontweight='bold')
    ax.text(1.98, 1.42, 'trainable parameters', ha='center', va='center', fontsize=13)
    ax.text(1.98, 1.12, '(3 × Dense(256))', ha='center', va='center', fontsize=11, color=P.dim)
    box(ax, P, 5.24, 1.70, 2.20, 1.10, "", P.c2)
    ax.text(5.24, 1.84, f'{R.n_train:,}', ha='center', va='center', fontsize=23, fontweight='bold')
    ax.text(5.24, 1.42, 'training samples', ha='center', va='center', fontsize=12)
    ax.text(WIDTH / 2, 0.36, f'≈ {R.n_params / R.n_train:.0f} parameters per training sample: far too much capacity',
            ha='center', va='center', fontsize=12, fontweight='bold')
    finish(fig, "dr_capacity_vs_data", P)


def draw_overfit_curves(P, R):
    """The real train and validation curves drift apart."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.3), layout="constrained")
    ep = range(1, len(R.base['loss']) + 1)
    for ax, key in zip(axes, ['loss', 'accuracy']):
        ax.plot(ep, R.base[key], color=P.c1, label='train')
        ax.plot(ep, R.base['val_' + key], color=P.c2, label='validation')
        ax.set_xlabel('epoch')
    best = int(np.argmin(R.base['val_loss'])) + 1
    axes[0].axvline(best, color=P.good, ls='--', lw=1.8, label=f'lowest val loss:\nepoch {best}')
    axes[0].set_title('Loss: validation turns up', fontsize=11.5)
    axes[0].set_ylim(0, 1.13)
    axes[0].legend(loc='upper left', bbox_to_anchor=(0.06, 1.02), fontsize=10)
    gap = R.base['accuracy'][-1] - R.base['val_accuracy'][-1]
    axes[1].set_title(f'Accuracy: gap {gap:.3f} at the end', fontsize=11.5)
    axes[1].legend(loc='center right', bbox_to_anchor=(1.0, 0.67), fontsize=10.5)
    finish(fig, "dr_overfit_curves", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 2 — Add Dropout
# ═════════════════════════════════════════════════════════════════════════════

def draw_dropout_concept(P, R):
    """Neurons during training (some off) and at prediction (all on)."""
    fig, ax = canvas(3.45)
    panels = [
        # training sample 1, training sample 2 (a different mask), prediction
        ([1, 0, 1, 1, 0, 1, 1, 0], 'TRAINING, sample 1', 'Dropout(0.3) zeroes\n3 of 8 here'),
        ([1, 1, 0, 1, 1, 0, 0, 1], 'TRAINING, sample 2', 'a different random\nset is zeroed'),
        ([1] * 8,                  'PREDICTION',         'model.predict():\nall neurons active'),
    ]
    for k, (mask, title, note) in enumerate(panels):
        mid = 1.12 + k * 2.18
        ax.text(mid, 3.22, title, ha='center', va='center', fontsize=11.5, fontweight='bold')
        ax.text(mid, 2.82, note, ha='center', va='center', fontsize=10.5, color=P.dim, linespacing=1.3)
        for i, keep in enumerate(mask):
            x, y = mid - 0.36 + (i % 2) * 0.72, 2.24 - (i // 2) * 0.62
            if keep:
                ax.add_patch(Circle((x, y), 0.225, facecolor=P.c2, edgecolor=P.c2, lw=1.8))
            else:
                ax.add_patch(Circle((x, y), 0.225, facecolor=P.soft(P.dim, 0.10),
                                    edgecolor=P.line_strong, lw=1.6))
                for s in (1, -1):
                    ax.plot([x - 0.13, x + 0.13], [y - 0.13 * s, y + 0.13 * s], color=P.bad,
                            lw=2.6, solid_capstyle='round')
        if k:
            ax.plot([mid - 1.09] * 2, [0.15, 3.30], color=P.line, lw=1)
    finish(fig, "dr_dropout_concept", P)


def two_runs(P, first, second, keys, titles, names, places):
    """Two panels: the run without the technique (quiet) and the run with it."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.2), layout="constrained")
    ep = range(1, len(first['loss']) + 1)
    for ax, key, title, place in zip(axes, keys, titles, places):
        ax.plot(ep, first[key], color=P.faint, lw=1.8, label=names[0])
        ax.plot(ep, second[key], color=P.c2, lw=2.2, label=names[1])
        ax.set_xlabel('epoch')
        ax.set_title(title, fontsize=11.5)
        ax.legend(loc=place, fontsize=10)
        if key.endswith('loss'):
            ax.set_ylim(bottom=0)
    return fig, axes


def draw_dropout_vs_baseline(P, R):
    """Real validation curves with and without dropout."""
    fig, axes = two_runs(P, R.base, R.drop, ['val_loss', 'val_accuracy'],
                         ['Validation loss', 'Validation accuracy'],
                         ['no dropout', 'Dropout(0.3)'], ['upper left', 'lower right'])
    last = len(R.base['loss'])
    axes[0].set_ylim(0, 1.0)
    axes[1].set_ylim(0.857, 0.942)      # room for the legend below the curves
    for run, dy in [(R.base, 0.035), (R.drop, 0.05)]:
        axes[0].text(last, run['val_loss'][-1] + dy, f"{run['val_loss'][-1]:.3f}",
                     ha='right', va='bottom', fontsize=11, fontweight='bold')
    finish(fig, "dr_dropout_vs_baseline", P)


def draw_dropout_rates(P, R):
    """The final validation loss for the rates 0.1, 0.3 and 0.5."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4), layout="constrained")
    losses = list(R.rates.values())
    bars = ax.bar([f'rate = {r}' for r in R.rates], losses, color=P.c2, width=0.6)
    best = int(np.argmin(losses))
    bars[best].set_edgecolor(P.good); bars[best].set_linewidth(4)
    for i, val in enumerate(losses):
        ax.text(i, val + 0.012, f'{val:.3f}' + (' (lowest)' if i == best else ''),
                ha='center', va='bottom', fontsize=13, fontweight='bold',
                color=P.good if i == best else P.text)
    ax.set_ylabel('final validation loss\n(lower is better)')
    ax.set_ylim(0, max(losses) + 0.08)
    ax.tick_params(axis='x', labelsize=12, labelcolor=P.text, length=0)
    ax.grid(False, axis='x')
    finish(fig, "dr_dropout_rates", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 3 — Batch Normalisation
# ═════════════════════════════════════════════════════════════════════════════

def draw_batchnorm_distribution(P, R):
    """Histograms before and after batch normalisation."""
    rng = np.random.default_rng(11)
    raw = rng.normal(2.1, 3.8, 4000)                 # a drifted distribution
    centred = (raw - raw.mean()) / raw.std()         # mean = 0, std = 1
    gamma, beta = 0.8, 0.3
    final = gamma * centred + beta                   # the learnable part: small reshape
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.75), layout="constrained")
    for ax, data, colour, title, middle, ticks in [
            (axes[0], raw,     P.faint, 'Before BN:\ndrifted',      raw.mean(), [-10, 0, 10]),
            (axes[1], centred, P.c2,    'Centred\nand scaled',      0,          [-4, -2, 0, 2, 4]),
            (axes[2], final,   P.c1,    'After learned\nγ·z + β',   beta,       [-4, -2, 0, 2, 4])]:
        ax.hist(data, bins=40, color=colour, edgecolor=P.card, linewidth=0.4)
        ax.axvline(middle, color=P.text, ls='--', lw=1.8)
        ax.set_title(title, fontsize=11.5)
        # abs(): the mean after centring is zero up to rounding, never print "-0.00"
        ax.set_xlabel(f'mean = {abs(data.mean()):.2f}\nstd = {data.std():.2f}', fontsize=11, color=P.text)
        ax.set_yticks([]); ax.set_xticks(ticks)
        ax.set_xlim(*((-15, 20) if ax is axes[0] else (-5, 5)))
        ax.spines['left'].set_visible(False); ax.grid(False)
    finish(fig, "dr_batchnorm_distribution", P)


def draw_batchnorm_smoothing(P, R):
    """Real training and validation loss with and without batch normalisation."""
    fig, axes = two_runs(P, R.base, R.bn, ['loss', 'val_loss'],
                         ['Training loss', 'Validation loss: both overfit'],
                         ['no BatchNorm', 'with BatchNorm'], ['upper right', 'upper left'])
    axes[1].set_ylim(0, 1.0)
    finish(fig, "dr_batchnorm_smoothing", P)


def draw_combined_block(P, R):
    """Dense → BatchNorm → Dropout."""
    fig, ax = canvas(1.75)
    stages = [
        ("Dense\n(256, relu)",      1.18, P.c2,    "compute\nactivations"),
        ("Batch-\nNormalization()", 1.62, P.c4,    "stabilise mean ≈ 0,\nstd ≈ 1"),
        ("Dropout\n(0.3)",          1.18, P.c1,    "zero 30%\nof neurons"),
        ("next\nblock",             1.05, P.faint, "or final\nDense head"),
    ]
    left, gap = 0.12, 0.443
    for i, (label, w, colour, note) in enumerate(stages):
        x = left + w / 2
        box(ax, P, x, 1.22, w, 0.80, label, colour, size=11.5)
        ax.text(x, 0.40, note, ha='center', va='center', fontsize=10.5, color=P.dim, linespacing=1.35)
        if i < 3:
            arrow(ax, P, (left + w, 1.22), (left + w + gap, 1.22), lw=1.9)
        left += w + gap
    finish(fig, "dr_combined_block", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 4 — Early Stopping
# ═════════════════════════════════════════════════════════════════════════════

def draw_early_stopping_curves(P, R):
    """The real early stopping run with the best epoch and the stop."""
    run, val = len(R.es['loss']), R.es['val_loss']
    best = int(np.argmin(val)) + 1
    fig, ax = plt.subplots(figsize=(WIDTH, 3.9), layout="constrained")
    ep = range(1, run + 1)
    ax.axvspan(best + 0.5, run + 0.5, color=P.warn, alpha=0.13, lw=0)
    ax.axvline(run, color=P.dim, ls='--', lw=1.8)
    ax.plot(ep, R.es['loss'], color=P.c1, label='train loss')
    ax.plot(ep, val, color=P.c2, label='validation loss')
    ax.plot(best, val[best - 1], 'o', color=P.c4, markersize=14,
            markeredgecolor=P.text, markeredgewidth=1.4, zorder=5, ls='none',
            label=f'best validation loss: epoch {best}')
    top = max(max(R.es['loss']), max(val))
    ax.text((best + 0.5 + run) / 2, top * 0.79, f'{run - best} non-improving\nepochs',
            ha='center', va='center', fontsize=11, color=P.warn, fontweight='bold')
    ax.text(run - 0.12, top, f'training stopped:\nepoch {run} of 200', ha='right', va='top',
            fontsize=11, fontweight='bold')
    ax.set_xlabel('epoch'); ax.set_ylabel('loss')
    ax.set_xticks(list(ep)); ax.set_xlim(0.7, run + 0.5)
    fig.legend(loc='outside lower center', ncols=3, fontsize=10, handletextpad=0.5, columnspacing=1.3)
    finish(fig, "dr_early_stopping_curves", P)


def draw_patience_timeline(P, R):
    """The patience counter, epoch by epoch (example numbers)."""
    fig, ax = canvas(2.75)
    events = [
        ('Epoch 18', '0.169', '↓ best',    P.good),
        ('Epoch 19', '0.174', 'count = 1', P.warn),
        ('Epoch 20', '0.177', 'count = 2', P.warn),
        ('Epoch 21', '0.179', 'count = 3', P.warn),
        ('Epoch 22', '0.181', 'count = 4', P.warn),
        ('Epoch 23', '0.184', 'count = 5', P.bad),
    ]
    w, step, y = 0.98, 1.085, 1.86
    for i, (epoch, loss, note, colour) in enumerate(events):
        x = 0.59 + i * step
        box(ax, P, x, y, w, 1.56, "", colour)
        ax.text(x, y + 0.56, epoch, ha='center', va='center', fontsize=11, fontweight='bold')
        ax.text(x, y + 0.13, f'val_loss\n{loss}', ha='center', va='center', fontsize=10.5, linespacing=1.3)
        ax.text(x, y - 0.33, note, ha='center', va='center', fontsize=10.5, fontweight='bold', color=colour)
        if i == 5:
            ax.text(x, y - 0.57, 'STOP', ha='center', va='center', fontsize=11, fontweight='bold', color=colour)
    # restore_best_weights: from the last epoch back to the best one
    arrow(ax, P, (0.59 + 5 * step, y - 0.80), (0.59, y - 0.80), colour=P.c4, lw=2.6,
          connectionstyle="arc3,rad=-0.10")
    ax.text(WIDTH / 2, 0.24, 'restore_best_weights=True → rewind to epoch 18',
            ha='center', va='center', fontsize=12, fontweight='bold')
    finish(fig, "dr_patience_timeline", P)


DRAWINGS = [draw_capacity_vs_data, draw_overfit_curves, draw_dropout_concept,
            draw_dropout_vs_baseline, draw_dropout_rates, draw_batchnorm_distribution,
            draw_batchnorm_smoothing, draw_combined_block, draw_early_stopping_curves,
            draw_patience_timeline]

if __name__ == "__main__":
    results = compute()
    for P in each_look():
        for draw in DRAWINGS:
            draw(P, results)
    print(f"\n{len(DRAWINGS)} dropout / regularisation visuals written to portal/static/lecture_assets/, each in two looks")
