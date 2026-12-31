"""
Generate visuals for the four First-Neural-Network lectures (Stage 3.1).
    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_first_neural_network.py

Reproduces the binary intrusion-detection dataset used by every Stage 3.1
solution_*.py file and trains the same Keras Sequential models once, so the
training-curve and AUC visuals match exactly what learners see when they
run the labs. Then it draws every picture for the light and for the dark
look (see _look.py).
"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
import warnings
warnings.filterwarnings("ignore")

from types import SimpleNamespace
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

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


def box(ax, P, x, y, w, h, label, colour, size=10):
    """A softly filled box with its middle at x, y."""
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor=P.soft(colour, 0.20), edgecolor=colour, lw=1.6))
    if label:
        ax.text(x, y, label, ha="center", va="center", fontsize=size,
                fontweight="bold", color=P.text, linespacing=1.35)


def node(ax, P, x, y, r, colour, label="", size=13):
    """A softly filled circle."""
    ax.add_patch(Circle((x, y), r, facecolor=P.soft(colour, 0.26), edgecolor=colour, lw=1.8, zorder=3))
    if label:
        ax.text(x, y, label, ha="center", va="center", fontsize=size, fontweight="bold", zorder=4)


def arrow(ax, P, start, end, colour=None, lw=1.6):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="->", color=colour or P.dim, lw=lw,
                                shrinkA=1, shrinkB=1, mutation_scale=12))


def finish(fig, stem, P):
    print(f"  wrote {save(fig, stem, P, bbox_inches=None).name}")


# ── Train once, draw twice ────────────────────────────────────────────────────
def compute():
    from sklearn.datasets import make_classification
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    import tensorflow as tf
    from tensorflow import keras

    tf.config.experimental.enable_op_determinism()   # same run, same numbers

    # the lab dataset (same as solution_compile_and_train.py)
    keras.utils.set_random_seed(42)
    X, y = make_classification(
        n_samples=2000, n_features=10, n_informative=6,
        weights=[0.9, 0.1], flip_y=0.05, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    def fit(units, epochs):
        keras.utils.set_random_seed(42)
        parts = [keras.layers.Dense(units[0], activation='relu', input_shape=(X_train_s.shape[1],))]
        parts += [keras.layers.Dense(u, activation='relu') for u in units[1:]]
        model = keras.Sequential(parts + [keras.layers.Dense(1, activation='sigmoid')])
        model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
        h = model.fit(X_train_s, y_train, epochs=epochs, batch_size=32,
                      validation_split=0.2, verbose=0)
        return model, dict(h.history)

    def auc(model):
        return roc_auc_score(y_test, model.predict(X_test_s, verbose=0).flatten())

    R = SimpleNamespace()
    print("\n  training the lecture-3 model for real curves (this takes ~30s) ...")
    _, R.history = fit([64, 32], 100)
    print("  training the lecture-4 networks and LR for the AUC comparison ...")
    two, _ = fit([64, 32], 20)
    auc_two = auc(two)
    three, _ = fit([64, 64, 32], 20)
    lr = LogisticRegression(max_iter=1000, random_state=42).fit(X_train_s, y_train)
    R.aucs = [roc_auc_score(y_test, lr.predict_proba(X_test_s)[:, 1]), auc_two, auc(three)]

    H = R.history
    print(f"  training curves: train={H['accuracy'][-1]:.3f}, val={H['val_accuracy'][-1]:.3f}, "
          f"lowest val loss {min(H['val_loss']):.3f} @ epoch {int(np.argmin(H['val_loss'])) + 1}")
    print("  AUC: LR={:.3f}, 2-NN={:.3f}, 3-NN={:.3f}".format(*R.aucs))
    return R


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 1 — From NumPy to Keras
# ═════════════════════════════════════════════════════════════════════════════

def draw_dense_neuron(P, R):
    """Anatomy of a single Dense neuron."""
    fig, ax = canvas(3.75)
    for x, title in [(0.62, '1. inputs'), (1.98, '2. multiply\nby weights'),
                     (3.35, '3. sum\n+ bias'), (4.75, '4. activation')]:
        ax.text(x, 3.48, title, ha='center', va='center', fontsize=11, color=P.dim, linespacing=1.25)
    sx, sy, r = 3.35, 2.02, 0.33
    for i, y in enumerate([2.95, 2.33, 1.71, 1.09]):
        node(ax, P, 0.62, y, 0.23, P.faint, 'x' + '₁₂₃₄'[i], size=13)
        arrow(ax, P, (0.86, y), (sx - r, sy + (y - sy) * 0.16), lw=1.4)
        # the weight sits on its line
        t = 0.42
        ax.text(0.86 + (sx - r - 0.86) * t, y + (sy + (y - sy) * 0.16 - y) * t, 'w' + '₁₂₃₄'[i],
                ha='center', va='center', fontsize=12.5, fontweight='bold', color=ink(P, P.c2),
                bbox=dict(boxstyle='round,pad=0.12', facecolor=P.card, edgecolor='none'))
    node(ax, P, sx, sy, r, P.c2, 'Σ', size=22)
    node(ax, P, sx, 1.00, 0.21, P.c4, 'b', size=13)
    arrow(ax, P, (sx, 1.21), (sx, sy - r), colour=P.c4, lw=1.8)
    ax.text(3.92, sy + 0.12, 'z', ha='center', va='bottom', fontsize=14, fontweight='bold')
    arrow(ax, P, (sx + r, sy), (4.25, sy), lw=1.9)
    box(ax, P, 4.75, sy, 1.00, 0.66, 'relu', P.c1, size=15)
    arrow(ax, P, (5.25, sy), (5.76, sy), lw=1.9)
    ax.text(5.81, sy, 'output', ha='left', va='center', fontsize=12, fontweight='bold')
    ax.text(WIDTH / 2, 0.32, 'output = relu( x₁·w₁ + x₂·w₂ + x₃·w₃ + x₄·w₄ + b )',
            ha='center', va='center', fontsize=12.5,
            bbox=dict(boxstyle='round,pad=0.45', facecolor=P.soft(P.dim, 0.08), edgecolor=P.line_strong))
    finish(fig, "nn_dense_neuron", P)


def draw_sequential_wiring(P, R):
    """Every input connects to every neuron."""
    fig, ax = canvas(4.55)
    xi, xh, xo = 0.95, 3.25, 5.50
    yi, yh, yo = np.linspace(1.50, 3.30, 4), np.linspace(1.00, 3.80, 8), 2.40
    for a in yi:
        for b in yh:
            ax.plot([xi, xh], [a, b], color=P.faint, lw=0.8, alpha=0.60, zorder=1)
    for b in yh:
        ax.plot([xh, xo], [b, yo], color=P.faint, lw=0.8, alpha=0.75, zorder=1)
    # the discs stand on the lines, so their soft fill must be opaque: node() does that
    for a in yi:
        node(ax, P, xi, a, 0.16, P.faint)
    for b in yh:
        node(ax, P, xh, b, 0.155, P.c2)
    node(ax, P, xo, yo, 0.24, P.c3, 'σ', size=16)
    ax.text(xi, 4.27, 'Input\n(4 features)', ha='center', va='center', fontsize=11.5, fontweight='bold')
    ax.text(xh, 4.27, 'Dense(8, relu)', ha='center', va='center', fontsize=11.5, fontweight='bold',
            color=ink(P, P.c2))
    ax.text(xo, 3.02, 'Dense(1,\nsigmoid)', ha='center', va='center', fontsize=11.5, fontweight='bold',
            color=ink(P, P.c3))
    ax.text(xh, 0.62, '(4 × 8) + 8 = 40 params', ha='center', va='center', fontsize=11.5, color=ink(P, P.c2))
    ax.text(xo, 1.88, '(8 × 1) + 1\n= 9 params', ha='center', va='center', fontsize=11.5, color=ink(P, P.c3))
    ax.text(xh, 0.24, 'Total: 49 trainable parameters', ha='center', va='center', fontsize=12.5, fontweight='bold')
    finish(fig, "nn_sequential_wiring", P)


def draw_param_count(P, R):
    """The parameters of Dense(8) as a grid of weights plus a column of biases."""
    fig, ax = canvas(2.45)
    cell, x0, y0 = 0.36, 0.15, 0.55
    for i in range(4):
        for j in range(8):
            ax.add_patch(Rectangle((x0 + j * cell, y0 + i * cell), cell, cell,
                                   facecolor=P.soft(P.c2, 0.38), edgecolor=P.c2, lw=1.0))
    wx, mid, top = x0 + 4 * cell, y0 + 2 * cell, 2.23
    ax.text(wx, top, 'Weight matrix W:  shape (4, 8)', ha='center', va='center', fontsize=11.5,
            fontweight='bold', color=ink(P, P.c2))
    ax.text(wx, 0.28, '4 × 8 = 32 weights', ha='center', va='center', fontsize=11.5)
    bx, bh = 3.98, 4 * cell / 8
    for j in range(8):
        ax.add_patch(Rectangle((bx - cell / 2, y0 + j * bh), cell, bh,
                               facecolor=P.soft(P.c4, 0.38), edgecolor=P.c4, lw=1.0))
    ax.text(bx + 0.12, top, 'Bias b:  shape (8,)', ha='center', va='center', fontsize=11.5,
            fontweight='bold', color=ink(P, P.c4))
    ax.text(bx, 0.28, '8 biases', ha='center', va='center', fontsize=11.5)
    ax.text((x0 + 8 * cell + bx - cell / 2) / 2, mid, '+', ha='center', va='center', fontsize=24, fontweight='bold')
    ax.text(4.53, mid, '=', ha='center', va='center', fontsize=24, fontweight='bold')
    box(ax, P, 5.63, mid, 1.55, 0.95, '40', P.good, size=30)
    ax.text(5.63, 0.28, 'total params', ha='center', va='center', fontsize=11.5, fontweight='bold', color=P.good)
    finish(fig, "nn_param_count", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 2 — Build the Network (activations + output heads)
# ═════════════════════════════════════════════════════════════════════════════

def draw_activation_functions(P, R):
    """ReLU, sigmoid and softmax."""
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.95), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.05, wspace=0.05)
    x = np.linspace(-6, 6, 400)
    sig = 1 / (1 + np.exp(-x))
    for ax, y, colour in [(axes[0], np.maximum(0, x), P.c1), (axes[1], sig, P.c2)]:
        ax.axhline(0, color=P.line_strong, lw=0.9); ax.axvline(0, color=P.line_strong, lw=0.9)
        ax.fill_between(x, y, 0, color=colour, alpha=0.18, lw=0)
        ax.plot(x, y, color=colour, lw=3)
        ax.set_xlabel('input z'); ax.set_xticks([-5, 0, 5])
    axes[0].set_title('ReLU\nfor hidden layers', fontsize=11)
    axes[0].set_ylabel('max(0, z)')
    axes[0].text(-5.9, 0.45, '"off" for\nnegative\ninput', fontsize=10, color=P.dim)
    axes[0].text(2.15, 0.30, 'linear\nramp', fontsize=10, color=P.text)

    axes[1].axhline(1, color=P.line_strong, lw=0.9, ls=':')
    axes[1].set_title('Sigmoid\nfor binary output', fontsize=11)
    axes[1].set_ylabel('1 / (1 + exp(−z))')
    axes[1].set_ylim(-0.08, 1.15); axes[1].set_yticks([0, 0.5, 1])
    axes[1].text(-5.9, 0.66, 'P(positive)\n∈ [0, 1]', fontsize=10, color=P.dim)

    logits = np.array([2.0, 1.0, 0.1])
    probs = np.exp(logits - logits.max()); probs /= probs.sum()
    axes[2].bar(['A', 'B', 'C'], probs, color=[P.c1, P.c2, P.c3])
    for i, p in enumerate(probs):
        axes[2].text(i, p + 0.02, f'{p:.2f}', ha='center', fontsize=11, fontweight='bold')
    axes[2].set_title('Softmax\nfor N-class output', fontsize=11)
    axes[2].set_ylabel('probability'); axes[2].set_xlabel('class')
    axes[2].set_ylim(0, 1); axes[2].set_yticks([0, 0.5, 1])
    axes[2].grid(False, axis='x')
    axes[2].text(2.4, 0.86, f'sums to {probs.sum():.2f}', ha='right', fontsize=10, color=P.dim)
    finish(fig, "nn_activation_functions", P)


def draw_output_heads(P, R):
    """The same hidden layer with a binary and with a multi-class output."""
    fig, ax = canvas(3.35)
    ax.plot([WIDTH / 2] * 2, [0.20, 3.20], color=P.line, lw=1)
    ys = [2.06, 1.62, 1.18]
    softmax = [('0.66', P.c1), ('0.24', P.c2), ('0.10', P.c3)]
    for x0, title, loss in [(0.0, 'Binary classification', 'binary_crossentropy'),
                            (WIDTH / 2, 'Multi-class (3 classes)', 'sparse_categorical_crossentropy')]:
        hx, ox, bx = x0 + 0.55, x0 + 1.72, x0 + 2.70
        many = x0 > 0
        ax.text(x0 + WIDTH / 4, 3.13, title, ha='center', va='center', fontsize=12.5, fontweight='bold')
        ax.text(x0 + 0.12, 2.62, 'Hidden:\nDense(64, relu)', ha='left', va='center', fontsize=10.5, color=P.dim)
        outs = [(y, c, '') for y, (_, c) in zip(ys, softmax)] if many else [(ys[1], P.c3, 'σ')]
        for y in ys:
            for yo, _, _ in outs:
                ax.plot([hx, ox], [y, yo], color=P.faint, lw=0.9, alpha=0.8, zorder=1)
        for y in ys:
            node(ax, P, hx, y, 0.15, P.faint)
        for yo, colour, sign in outs:
            r = 0.16 if many else 0.24
            node(ax, P, ox, yo, r, colour, sign, size=16)
            arrow(ax, P, (ox + r, yo), (bx - 0.40, yo), lw=1.5)
        ax.text(ox, 0.76, 'Dense(3, softmax)' if many else 'Dense(1, sigmoid)',
                ha='center', va='center', fontsize=10.5, fontweight='bold')
        if many:
            box(ax, P, bx, ys[1], 0.80, 1.24, "", P.faint)
            for y, (value, colour) in zip(ys, softmax):
                ax.add_patch(Circle((bx - 0.24, y), 0.055, facecolor=colour, edgecolor='none', zorder=4))
                ax.text(bx + 0.08, y, value, ha='center', va='center', fontsize=12.5, fontweight='bold')
            ax.text(bx - 0.02, 2.46, 'sums to 1.00', ha='center', va='center', fontsize=10.5, color=P.dim)
        else:
            box(ax, P, bx, ys[1], 0.80, 0.56, '0.82', P.c3, size=16)
            ax.text(bx, 2.10, 'P(attack)', ha='center', va='center', fontsize=10.5, color=P.dim)
        ax.text(x0 + WIDTH / 4, 0.33, f'loss: {loss}', ha='center', va='center', fontsize=10.5, color=P.dim)
    finish(fig, "nn_output_heads", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 3 — Compile and Train (training loop + real curves)
# ═════════════════════════════════════════════════════════════════════════════

def draw_training_loop(P, R):
    """The forward and the backward pass of one mini-batch."""
    fig, ax = canvas(3.75)
    w, h, x0, step = 1.08, 0.66, 0.64, 1.33
    forward = [("Batch input\n(32 × 10)", P.c2), ("Dense(64)\nrelu", P.c2), ("Dense(32)\nrelu", P.c2),
               ("Dense(1)\nsigmoid", P.c2), ("Loss\n(BCE)", P.c3)]
    backward = [("Update\nall W", P.c4), ("Grad W₁", P.c1), ("Grad W₂", P.c1), ("Grad W₃", P.c1),
                ("∂L/∂output", P.c3)]
    top, low = 2.90, 1.62
    ax.text(0.10, 3.50, 'FORWARD PASS: predict → compute loss', va='center', fontsize=11.5, fontweight='bold')
    ax.text(0.10, 1.05, 'BACKWARD PASS: propagate gradients → update weights', va='center', fontsize=11.5,
            fontweight='bold')
    for i in range(5):
        x = x0 + i * step
        box(ax, P, x, top, w, h, *forward[i], size=10.5)
        box(ax, P, x, low, w, h, *backward[i], size=10.5)
        if i:
            arrow(ax, P, (x - step + w / 2, top), (x - w / 2, top), lw=1.9)
            arrow(ax, P, (x - w / 2, low), (x - step + w / 2, low), lw=1.9)
    last = x0 + 4 * step
    arrow(ax, P, (last, top - h / 2), (last, low + h / 2), lw=1.9)
    ax.add_patch(FancyBboxPatch((0.10, 0.18), WIDTH - 0.20, 0.50, boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor=P.soft(P.dim, 0.08), edgecolor=P.line_strong, lw=1.2))
    ax.text(WIDTH / 2, 0.43, 'repeat for every batch:  40 steps = one epoch', ha='center', va='center',
            fontsize=12, fontweight='bold')
    finish(fig, "nn_training_loop", P)


def draw_training_curves(P, R):
    """The real history of the lab model over 100 epochs."""
    H = R.history
    low = int(np.argmin(H['val_loss'])) + 1
    ep = range(1, len(H['loss']) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.3), layout="constrained")
    for ax, key in zip(axes, ['loss', 'accuracy']):
        ax.plot(ep, H[key], color=P.c1, label='train')
        ax.plot(ep, H['val_' + key], color=P.c2, label='validation')
        ax.set_xlabel('epoch')
    axes[0].axvline(low, color=P.good, ls='--', lw=1.8, label=f'lowest val loss:\nepoch {low}')
    axes[0].set_ylim(0, 0.62)
    axes[0].set_title('Loss: validation turns up', fontsize=11.5)
    axes[0].legend(loc='upper right', fontsize=10)
    axes[1].set_title('Accuracy', fontsize=11.5)
    axes[1].legend(loc='lower right', fontsize=10)
    finish(fig, "nn_training_curves", P)


def draw_validation_split(P, R):
    """Train, validation and test portions of the 2,000 samples."""
    fig, ax = canvas(1.95)
    scale, x0, y, h = 6.36 / 2000, 0.12, 1.02, 0.56
    parts = [(1280, 'Training portion (1280)', 'weights actually update here', P.c1),
             (320,  'Validation\n(320)',       'monitored,\nno updates', P.c2),
             (400,  'Test\n(400)',             'sealed until\nthe very end', P.c3)]
    x = x0
    for n, label, role, colour in parts:
        w = n * scale
        ax.add_patch(Rectangle((x + 0.02, y - h / 2), w - 0.04, h, facecolor=P.soft(colour, 0.24),
                               edgecolor=colour, lw=1.6))
        ax.text(x + w / 2, y, label, ha='center', va='center', fontsize=11, fontweight='bold', linespacing=1.25)
        ax.text(x + w / 2, 0.36, role, ha='center', va='center', fontsize=10, color=P.dim, linespacing=1.3)
        x += w
    for a, b, label in [(0, 1600, 'X_train (1600, fed to model.fit)'), (1600, 2000, 'X_test (untouched)')]:
        xa, xb = x0 + a * scale + 0.03, x0 + b * scale - 0.03
        ax.plot([xa, xa, xb, xb], [1.40, 1.50, 1.50, 1.40], color=P.dim, lw=1.4)
        ax.text((xa + xb) / 2, 1.70, label, ha='center', va='center', fontsize=10.5)
    finish(fig, "nn_validation_split", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 4 — Evaluate and Improve
# ═════════════════════════════════════════════════════════════════════════════

def draw_threshold_pipeline(P, R):
    """From a probability to a class label."""
    fig, ax = canvas(3.15)
    x1, x2, x3 = 1.00, 3.20, 5.40
    for x, title in [(x1, 'sigmoid output'), (x2, '> 0.5 ?'), (x3, 'predicted label')]:
        ax.text(x, 2.90, title, ha='center', va='center', fontsize=12.5, fontweight='bold')
    for i, p in enumerate([0.92, 0.14, 0.67, 0.03]):
        y, attack = 2.42 - i * 0.62, p > 0.5
        box(ax, P, x1, y, 1.20, 0.44, f'{p:.2f}', P.faint, size=14)
        arrow(ax, P, (x1 + 0.60, y), (x2 - 0.42, y), lw=1.6)
        ax.text(x2, y, '✓ yes' if attack else '✗ no', ha='center', va='center', fontsize=13.5,
                fontweight='bold', color=P.text if attack else P.dim)
        arrow(ax, P, (x2 + 0.42, y), (x3 - 0.75, y), lw=1.6)
        box(ax, P, x3, y, 1.50, 0.44, '1 = attack' if attack else '0 = benign',
            P.bad if attack else P.good, size=13)
    finish(fig, "nn_threshold_pipeline", P)


def draw_nn_vs_lr_auc(P, R):
    """Real AUC of the baseline and of the two networks."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.6), layout="constrained")
    names = ['Logistic\nRegression', '2-layer\nNN', '3-layer\nNN']
    ax.bar(names, R.aucs, color=[P.faint, P.c1, P.c2], width=0.6)
    for i, val in enumerate(R.aucs):
        ax.text(i, val + 0.008, f'{val:.3f}', ha='center', va='bottom', fontsize=14, fontweight='bold')
    ax.set_ylabel('test ROC-AUC\n(axis starts at 0.45)')
    ax.set_ylim(0.45, 1.0)
    ax.axhline(0.5, color=P.text, ls='--', lw=1.5)
    ax.text(0.5, 0.508, 'random\n(0.5)', ha='center', va='bottom', fontsize=10)
    ax.tick_params(axis='x', labelsize=12, labelcolor=P.text, length=0)
    ax.grid(False, axis='x')
    finish(fig, "nn_nn_vs_lr_auc", P)


DRAWINGS = [draw_dense_neuron, draw_sequential_wiring, draw_param_count,
            draw_activation_functions, draw_output_heads, draw_training_loop,
            draw_training_curves, draw_validation_split, draw_threshold_pipeline,
            draw_nn_vs_lr_auc]

if __name__ == "__main__":
    results = compute()
    for P in each_look():
        for draw in DRAWINGS:
            draw(P, results)
    print(f"\n{len(DRAWINGS)} first-neural-network visuals written to portal/static/lecture_assets/, each in two looks")
