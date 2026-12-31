"""
Generate visuals for the four Hyperparameter Tuning lectures (Stage 3.4).
    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_hyperparameter_tuning.py

Reproduces the make_classification(2000, 20) dataset used by the Stage 3.4
solution_*.py files of exercises 2 to 4 and runs the same Adam(0.001) Dense(64,32,1) network across
the same learning rate, batch size, and architecture grids once, so the numbers
in the visuals match what learners see when they run the labs. Then it draws
every picture for the light and for the dark look (see _look.py).
"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
import warnings
warnings.filterwarnings("ignore")

from types import SimpleNamespace
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch, Rectangle

from _look import each_look, save

WIDTH = 6.6      # inches: with the dpi of _look.py this is the 920 px of the page


# ── Drawing helpers (on a canvas one unit is one inch) ────────────────────────
def canvas(height):
    fig = plt.figure(figsize=(WIDTH, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH); ax.set_ylim(0, height); ax.axis("off")
    return fig, ax


def ink(P, colour):
    """The readable text colour that belongs to a series colour."""
    return {P.c1: P.s1, P.c2: P.s3, P.c3: P.s4, P.c4: P.warn}.get(colour, colour)


def panel(ax, P, x, y, w, h, colour, amount=0.10):
    """A softly filled panel with its lower left corner at x, y."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.10",
                                facecolor=P.soft(colour, amount), edgecolor=colour, lw=1.6))


def brightness(colour):
    """Relative luminance, to choose the text colour on a coloured cell."""
    parts = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in to_rgb(colour)]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def text_on(P, fill):
    """The text or the card colour, whichever stands out more on this fill."""
    def contrast(c):
        a, b = sorted([brightness(c), brightness(fill)])
        return (b + 0.05) / (a + 0.05)
    return max((P.text, P.card), key=contrast)


def finish(fig, stem, P):
    print(f"  wrote {save(fig, stem, P, bbox_inches=None).name}")


# ── Train once, draw twice ────────────────────────────────────────────────────
def compute():
    from sklearn.datasets import make_classification
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    import tensorflow as tf
    from tensorflow import keras

    # the lab dataset (same as Stage 3.4 exercises 2 to 4)
    keras.utils.set_random_seed(42)
    tf.config.experimental.enable_op_determinism()
    X, y = make_classification(n_samples=2000, n_features=20, n_informative=10,
                               n_redundant=5, n_clusters_per_class=4,
                               random_state=42)
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_val   = scaler.transform(X_val)

    def build_model(lr=0.001, units=(64, 32)):
        keras.utils.set_random_seed(42)
        m = keras.Sequential()
        m.add(keras.layers.Input(shape=(20,)))
        for u in units:
            m.add(keras.layers.Dense(u, activation='relu'))
        m.add(keras.layers.Dense(1, activation='sigmoid'))
        m.compile(optimizer=keras.optimizers.Adam(learning_rate=lr),
                  loss='binary_crossentropy',
                  metrics=['accuracy'])
        return m

    R = SimpleNamespace()
    print("\n  training tiny model for the weights snapshot ...")
    snap = build_model()
    R.before = snap.layers[0].get_weights()[0].copy()
    snap.fit(X_train, y_train, epochs=20, batch_size=32,
             validation_data=(X_val, y_val), verbose=0)
    R.after = snap.layers[0].get_weights()[0].copy()

    print("  training 3 learning rate experiments (1e-3, 1e-1, 1e-5) ...")
    R.lr = {}
    for lr in [0.001, 0.1, 0.00001]:
        h = build_model(lr=lr).fit(X_train, y_train, epochs=30,
                                   validation_data=(X_val, y_val), verbose=0)
        R.lr[lr] = dict(h.history)
        print(f"     lr={lr:<8} val_acc = {h.history['val_accuracy'][-1]:.4f}, "
              f"loss {h.history['loss'][0]:.2f} to {h.history['loss'][-1]:.2f}")

    print("  training 3 batch size experiments (32, 512, full=1600) ...")
    R.batch = []
    for bs in [32, 512, len(X_train)]:
        m = build_model()
        h = m.fit(X_train, y_train, epochs=30, batch_size=bs,
                  validation_data=(X_val, y_val), verbose=0)
        R.batch.append((bs, h.history['val_accuracy'][-1]))
        print("     bs={:<5} acc={:.4f}".format(*R.batch[-1]))

    print("  running the grid search (3 widths x 3 depths = 9 models) ...")
    R.grid = []
    for depth in [1, 2, 3]:
        for units in [32, 64, 128]:
            m = build_model(units=(units,) * depth)
            m.fit(X_train, y_train, epochs=30, batch_size=64,
                  validation_data=(X_val, y_val), verbose=0)
            _, acc = m.evaluate(X_val, y_val, verbose=0)
            R.grid.append((units, depth, acc, m.count_params()))
            print("     units={:>3}, depth={} acc={:.4f}, params={:,}".format(*R.grid[-1]))
    return R


# ============================================================
# LECTURE 1 — What Are Hyperparameters?
# ============================================================

def draw_params_vs_hyperparams(P, R):
    """Two clearly separated buckets."""
    fig, ax = canvas(3.05)
    buckets = [
        (0.08, P.c4, "YOU set\n(hyperparameters)", "before model.fit()",
         ["units=64", "learning_rate=0.001", "batch_size=32", "epochs=20",
          "activation='relu'", "dropout_rate=0.3"]),
        (3.36, P.c2, "TRAINING learns\n(parameters)", "inside model.fit(): gradient descent",
         ["W1 (20, 64)  1280 weights", "b1 (64,)       64 biases",
          "W2 (64, 32)  2048 weights", "b2 (32,)       32 biases",
          "W3 (32, 1)     32 weights", "b3 (1,)         1 bias"]),
    ]
    w = 3.16
    for x, colour, title, when, lines in buckets:
        panel(ax, P, x, 0.08, w, 2.89, colour)
        ax.text(x + w / 2, 2.64, title, ha='center', va='center', fontsize=12.5, fontweight='bold',
                color=ink(P, colour), linespacing=1.3)
        ax.text(x + w / 2, 2.20, when, ha='center', va='center', fontsize=10.5, color=P.dim)
        for i, line in enumerate(lines):
            table = colour == P.c2       # the right bucket is a small table: one left edge
            ax.text(x + (0.42 if table else w / 2), 1.82 - 0.29 * i, line, ha='left' if table else 'center',
                    va='center', fontsize=11, family='monospace')
    finish(fig, "hp_params_vs_hyperparams", P)


def draw_weights_before_after(P, R):
    """The same weight matrix before and after training, and the change."""
    delta = R.after - R.before
    vmax, dmax = max(abs(R.before).max(), abs(R.after).max()), abs(delta).max()
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.35), layout="constrained", sharey=True)
    for ax, W, limit, title in [(axes[0], R.before, vmax, 'BEFORE\ntraining'),
                                (axes[1], R.after, vmax, 'AFTER\n20 epochs'),
                                (axes[2], delta, dmax, 'Change:\nafter − before')]:
        im = ax.imshow(W, cmap=P.cmap_two(), vmin=-limit, vmax=limit, aspect='auto', interpolation='nearest')
        ax.set_title(title, fontsize=11.5)
        ax.set_xlabel('output unit'); ax.set_xticks([0, 20, 40, 60]); ax.set_yticks([0, 5, 10, 15])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(True)
        if ax is not axes[0]:            # the first two panels share one scale
            tick = 0.4 if limit > 0.4 else 0.2
            bar = fig.colorbar(im, ax=axes[:2] if ax is axes[1] else ax, location='bottom',
                               shrink=0.75 if ax is axes[1] else 1.0, aspect=22 if ax is axes[1] else 14,
                               ticks=[-tick, 0, tick])
            bar.ax.set_xticklabels([f'−{tick}', '0', f'+{tick}'])
            bar.outline.set_edgecolor(P.line_strong)
    axes[0].set_ylabel('input feature')
    finish(fig, "hp_weights_before_after", P)


def draw_inventory(P, R):
    """The hyperparameters in three groups."""
    fig, ax = canvas(3.25)
    groups = [
        ("Architecture", P.c2, [
            ("n_hidden_layers", "1 – 5"),
            ("units_per_layer", "8 – 512"),
            ("activation (hidden)", "relu / elu / tanh"),
            ("activation (out)", "sigmoid / softmax")]),
        ("Regularisation", P.c1, [
            ("dropout_rate", "0.1 – 0.5"),
            ("L2 weight decay", "0 – 0.01"),
            ("early stopping", "patience 3 – 10"),
            ("data augmentation", "yes / no")]),
        ("Optimiser & Training", P.c4, [
            ("optimizer", "Adam / SGD / RMSProp"),
            ("learning_rate", "1e-4 – 1e-1"),
            ("batch_size", "16 – 2048"),
            ("epochs", "10 – 500")]),
    ]
    w, step = 2.08, 2.18
    for k, (title, colour, items) in enumerate(groups):
        x = 0.08 + k * step
        panel(ax, P, x, 0.08, w, 3.09, colour, 0.06)
        panel(ax, P, x, 2.73, w, 0.44, colour, 0.30)
        ax.text(x + w / 2, 2.95, title, ha='center', va='center', fontsize=12, fontweight='bold')
        for i, (name, values) in enumerate(items):
            y = 2.47 - 0.62 * i
            ax.text(x + 0.14, y, name, va='center', fontsize=11, fontweight='bold')
            ax.text(x + 0.14, y - 0.22, values, va='center', fontsize=11, color=P.dim)
    finish(fig, "hp_inventory", P)


# ============================================================
# LECTURE 2 — Learning Rate Sensitivity
# ============================================================

XS = np.linspace(-3, 3, 400)

def bowl(ax, P):
    """The loss surface with one weight, used in two lectures."""
    ax.plot(XS, XS ** 2 + 0.3, color=P.faint, linewidth=2)
    ax.set_xlabel('weight')
    ax.set_xlim(-3, 3); ax.set_ylim(0, 10)
    ax.set_xticks([-2, 0, 2]); ax.set_yticks([0, 5, 10])


def draw_lr_step_size(P, R):
    """Three step sizes on the same loss surface."""
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 3.0), layout="constrained", sharey=True)
    for ax, rate, colour, title, note in [
            (axes[0], 0.05, P.bad,  'too small\n(e.g. lr = 0.0001)',  'still far from\nthe minimum\nafter 8 steps'),
            (axes[1], 0.3,  P.good, 'just right\n(e.g. lr = 0.001)', 'smooth descent\nto the\nminimum'),
            (axes[2], 0.96, P.warn, 'too large\n(e.g. lr = 0.1)',    'jumps over\nthe minimum\non every step')]:
        bowl(ax, P)
        path = [-2.6]
        for _ in range(8):
            path.append(path[-1] - rate * 2 * path[-1])
        ax.plot(path, [x ** 2 + 0.3 for x in path], 'o-', color=colour, markersize=6, linewidth=1.8)
        ax.set_title(title, color=colour, fontsize=11)
        ax.text(0, 9.9, note, ha='center', va='top', fontsize=10)
    axes[0].set_ylabel('loss')
    finish(fig, "hp_lr_step_size", P)


def draw_lr_loss_curves(P, R):
    """The real training loss for three learning rates."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.7), layout="constrained")
    for lr, name, colour, style in [
            (0.00001, 'lr = 0.00001 (too small)', P.bad,  '--'),
            (0.1,     'lr = 0.1 (too large)',     P.warn, '-.'),
            (0.001,   'lr = 0.001 (just right)',  P.good, '-')]:
        loss = R.lr[lr]['loss']
        ax.plot(range(1, len(loss) + 1), loss, color=colour, linewidth=2.4, ls=style, label=name)
    ax.set_xlabel('epoch'); ax.set_ylabel('training loss')
    ax.set_ylim(0, 0.85); ax.set_xlim(0.3, 30.7); ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
    ax.legend(loc='lower left', fontsize=10.5, handlelength=2.6)
    finish(fig, "hp_lr_loss_curves", P)


def draw_lr_diagnosis(P, R):
    """Symptom, diagnosis and fix."""
    fig, ax = canvas(2.95)
    rows = [
        ("Loss barely moves",        "lr too small",      "↑ 10×",   P.bad),
        ("Slow, then plateaus",      "lr slightly small", "↑ 2-3×",  P.warn),
        ("Falls, then spikes upward", "lr too large",     "↓ 10×",   P.warn),
        ("Immediately NaN",          "lr way too large",  "↓ 100×",  P.bad),
        ("Smooth, levels off",       "Goldilocks zone",   "keep it", P.good),
    ]
    xs, right = (0.20, 2.95, 5.24), 6.42
    for x, title in zip(xs, ["Symptom in loss curve", "Diagnosis", "Fix"]):
        ax.text(x, 2.70, title, va='center', fontsize=12, fontweight='bold')
    ax.plot([0.12, right + 0.06], [2.46, 2.46], color=P.line_strong, lw=1.4)
    for i, (symptom, diagnosis, fix, colour) in enumerate(rows):
        y = 2.18 - 0.47 * i
        ax.text(xs[0], y, symptom, va='center', fontsize=12)
        ax.text(xs[1], y, diagnosis, va='center', fontsize=12, fontweight='bold', color=colour)
        panel(ax, P, xs[2], y - 0.165, right - xs[2], 0.33, colour, 0.20)
        ax.text((xs[2] + right) / 2, y, fix, ha='center', va='center', fontsize=12, fontweight='bold')
        if i < 4:
            ax.plot([0.12, right + 0.06], [y - 0.235] * 2, color=P.line, lw=0.8)
    finish(fig, "hp_lr_diagnosis", P)


# ============================================================
# LECTURE 3 — Batch Size Effects
# ============================================================

def draw_batch_updates(P, R):
    """Many small steps against one big step in the same epoch."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.3), layout="constrained", sharey=True)
    rng = np.random.RandomState(0)
    path = [-2.7]
    for _ in range(50):
        g = 2 * path[-1] + rng.normal(0, 1.2)
        path.append(path[-1] - 0.06 * g)
    f = lambda x: x ** 2 + 0.3
    for ax, title in zip(axes, ['batch_size = 32:\n50 small noisy steps', 'batch_size = 1600 (full):\n1 big stable step']):
        bowl(ax, P)
        ax.set_title(title, fontsize=11.5)
    axes[0].plot(path, [f(x) for x in path], 'o-', color=P.c1, markersize=4, linewidth=1.2)
    axes[1].annotate('', xy=(0, f(0)), xytext=(-2.7, f(-2.7)),
                     arrowprops=dict(arrowstyle='->', color=P.c2, lw=2.8, mutation_scale=22, shrinkA=6, shrinkB=7))
    for ax, end in [(axes[0], path[-1]), (axes[1], 0)]:
        for x, colour, name, mark, place in [(-2.7, P.c4, 'start', 's', (-2.15, 7.75)), (end, P.good, 'end', 'o', (0.22, 2.0))]:
            ax.plot(x, f(x), mark, color=colour, markersize=10, markeredgecolor=P.card, markeredgewidth=1.3, zorder=5)
            ax.text(*place, name, ha='left', va='center', fontsize=11.5, fontweight='bold')
    axes[0].set_ylabel('loss')
    finish(fig, "hp_batch_updates", P)


def draw_sharp_vs_flat(P, R):
    """A sharp and a flat minimum of the same depth."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.8), layout="constrained")
    x = np.linspace(-5, 6, 880)
    sharp = 0.6 + 9.6 * np.exp(-((x - 2.4) ** 2) / 0.08)
    flat  = 0.6 + 9.4 * np.exp(-((x + 1.8) ** 2) / 1.4)
    loss = 12 - np.maximum(sharp, flat)
    ax.fill_between(x, loss, 0, color=P.dim, alpha=0.10, lw=0)
    ax.plot(x, loss, color=P.dim, linewidth=2.4)
    for px, depth, colour, mark, where, text in [
            (2.4, 12 - sharp.max(), P.bad, 'D', (2.4, 13.5), 'Sharp minimum\n(large-batch training)\npoor generalisation'),
            (-1.8, 12 - flat.max(), P.good, 'o', (-1.8, 13.5), 'Flat minimum\n(small-batch training)\nrobust to perturbation')]:
        ax.plot(px, depth, mark, color=colour, markersize=11, markeredgecolor=P.card, markeredgewidth=1.5, zorder=5)
        ax.text(*where, text, ha='center', va='center', fontsize=11, fontweight='bold',
                color=colour, linespacing=1.3)
    ax.set_xlabel('weight space'); ax.set_ylabel('loss')
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-5, 6); ax.set_ylim(0, 15.2)
    finish(fig, "hp_sharp_vs_flat", P)


def draw_batch_results(P, R):
    """Real accuracy for three batch sizes. Training times are left out: they
    change with every run and every computer."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3), layout="constrained")
    names = ['32', '512', f'{R.batch[2][0]:,} (full batch)']
    steps = [30 * int(np.ceil(1600 / b[0])) for b in R.batch]
    values = [b[1] for b in R.batch]
    ax.bar(range(3), values, color=[P.c1, P.c2, P.c3], width=0.6)
    for i, v in enumerate(values):
        ax.text(i, v + 0.015, f'{v:.4f}', ha='center', va='bottom', fontsize=13, fontweight='bold')
    ax.set_xticks(range(3), [f'{n}\n{s:,} corrections' for n, s in zip(names, steps)])
    ax.set_ylabel('final validation accuracy')
    ax.set_ylim(0, 1.0)
    ax.set_xlabel('batch size')
    ax.tick_params(axis='x', labelsize=11, labelcolor=P.text, length=0)
    ax.grid(False, axis='x')
    finish(fig, "hp_batch_results", P)


# ============================================================
# LECTURE 4 — Architecture Search
# ============================================================

def draw_grid_heatmap(P, R):
    """The real grid search, one cell for each trained model."""
    units, depths = [32, 64, 128], [1, 2, 3]
    acc = np.array([r[2] for r in R.grid]).reshape(3, 3)
    params = np.array([r[3] for r in R.grid]).reshape(3, 3)
    best = np.unravel_index(np.argmax(acc), acc.shape)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.7), layout="constrained")
    im = ax.imshow(acc, cmap=P.cmap(P.c1), aspect='auto', vmin=acc.min() - 0.005, vmax=acc.max() + 0.005)
    for d in range(3):
        for u in range(3):
            colour = text_on(P, im.cmap(im.norm(acc[d, u])))
            win = (d, u) == best
            ax.text(u, d - 0.10, f'{acc[d, u]:.4f}' + (' best' if win else ''), ha='center', va='center',
                    fontsize=14, color=colour, fontweight='bold' if win else 'normal')
            ax.text(u, d + 0.23, f'{params[d, u]:,} params', ha='center', va='center', fontsize=10.5, color=colour)
            ax.add_patch(Rectangle((u - 0.5, d - 0.5), 1, 1, fill=False,
                                   edgecolor=P.c4 if win else P.card, linewidth=5 if win else 4, zorder=4 if win else 3))
    ax.set_xticks(range(3), [f'units = {u}' for u in units])
    ax.set_yticks(range(3), [f'depth = {d}' for d in depths])
    ax.tick_params(length=0, labelsize=11.5, labelcolor=P.text)
    ax.grid(False)
    ax.spines[['left', 'bottom']].set_visible(False)
    bar = fig.colorbar(im, ax=ax, label='val_accuracy', aspect=16, pad=0.02)
    bar.outline.set_edgecolor(P.line_strong)
    finish(fig, "hp_grid_heatmap", P)


def draw_grid_ranking(P, R):
    """All nine models, sorted."""
    ranked = sorted(R.grid, key=lambda r: r[2], reverse=True)
    accs = [r[2] for r in ranked]
    fig, ax = plt.subplots(figsize=(WIDTH, 4.0), layout="constrained")
    ax.barh(range(9), accs, color=[P.c4] + [P.c2] * 8, height=0.70)
    ax.set_yticks(range(9), [f'u={u}, d={d}' for u, d, _, _ in ranked])
    ax.invert_yaxis()
    ax.set_xlabel('val_accuracy (axis starts at 0.8375)')
    ax.set_xlim(min(accs) - 0.01, max(accs) + 0.022)
    ax.set_xticks([0.84, 0.85, 0.86, 0.87, 0.88, 0.89])
    for i, (_, _, a, p) in enumerate(ranked):
        ax.text(a + 0.0008, i, f'{a:.4f}  ({p:,} params)', va='center', fontsize=10.5,
                fontweight='bold' if i == 0 else 'normal')
    ax.tick_params(axis='y', labelsize=11, labelcolor=P.text, length=0)
    ax.grid(False)                       # every bar carries its number
    finish(fig, "hp_grid_ranking", P)


DRAWINGS = [draw_params_vs_hyperparams, draw_weights_before_after, draw_inventory,
            draw_lr_step_size, draw_lr_loss_curves, draw_lr_diagnosis,
            draw_batch_updates, draw_sharp_vs_flat, draw_batch_results,
            draw_grid_heatmap, draw_grid_ranking]

if __name__ == "__main__":
    results = compute()
    for P in each_look():
        for draw in DRAWINGS:
            draw(P, results)
    print(f"\n{len(DRAWINGS)} hyperparameter tuning visuals written to portal/static/lecture_assets/, each in two looks")
