"""
Generate visuals for the four CNN lectures (Stage 3.3).
    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_convolutional_networks.py

Trains the same Dense baseline and CNNs that the Stage 3.3 solution_*.py
files use (first 6,000 MNIST training images, same seeds) once, then draws 10
visuals (image vs flat vector, parameter comparison, shuffled-pixels demo,
filter sliding, max-pooling, shape trace, full architecture, real training
curves, CNN vs Dense bar chart, invented malware fingerprints), each for the
light and for the dark look (see _look.py).
"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
import warnings
warnings.filterwarnings("ignore")

from types import SimpleNamespace
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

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
    ax.text(x, y, label, ha="center", va="center", fontsize=size,
            fontweight="bold", color=P.text, linespacing=1.35)


def arrow(ax, P, start, end, colour=None, lw=1.6):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="->", color=colour or P.dim, lw=lw,
                                shrinkA=1, shrinkB=1, mutation_scale=12))


def finish(fig, stem, P):
    print(f"  wrote {save(fig, stem, P, bbox_inches=None).name}")


# ── Train once, draw twice ────────────────────────────────────────────────────
def compute():
    import tensorflow as tf
    from tensorflow import keras

    print("\n  loading MNIST ...")
    keras.utils.set_random_seed(42)
    tf.config.experimental.enable_op_determinism()
    (X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
    X_train, y_train = X_train[:6000], y_train[:6000]   # same 6,000 images as the labs
    X_train = X_train.astype('float32') / 255.0
    X_test  = X_test.astype('float32')  / 255.0
    X_train_4d = X_train[..., np.newaxis]
    X_test_4d  = X_test[..., np.newaxis]
    X_train_flat = X_train.reshape(-1, 784)
    X_test_flat  = X_test.reshape(-1, 784)

    R = SimpleNamespace()
    sample_idx = 7
    R.img, R.flat, R.digit = X_test[sample_idx], X_test_flat[sample_idx], int(y_test[sample_idx])

    print("  training Dense baseline (3 epochs, fast) ...")
    keras.utils.set_random_seed(42)
    m_dense = keras.Sequential([
        keras.layers.Dense(128, activation='relu', input_shape=(784,)),
        keras.layers.Dense(10,  activation='softmax'),
    ])
    m_dense.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
                    metrics=['accuracy'])
    m_dense.fit(X_train_flat, y_train, epochs=3, batch_size=128,
                validation_split=0.1, verbose=0)
    _, dense_acc = m_dense.evaluate(X_test_flat, y_test, verbose=0)

    print("  training 2-conv CNN (5 epochs) ...")
    keras.utils.set_random_seed(42)
    m_cnn = keras.Sequential([
        keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1)),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Conv2D(64, (3, 3), activation='relu'),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Flatten(),
        keras.layers.Dense(128, activation='relu'),
        keras.layers.Dense(10,  activation='softmax'),
    ])
    m_cnn.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    h_cnn = m_cnn.fit(X_train_4d, y_train, epochs=5, batch_size=128,
                      validation_split=0.1, verbose=0)
    _, cnn_acc = m_cnn.evaluate(X_test_4d, y_test, verbose=0)

    print("  training 3-conv CNN (5 epochs) ...")
    keras.utils.set_random_seed(42)
    m_cnn3 = keras.Sequential([
        keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1)),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Conv2D(64, (3, 3), activation='relu'),
        keras.layers.MaxPooling2D((2, 2)),
        keras.layers.Conv2D(64, (3, 3), activation='relu'),
        keras.layers.Flatten(),
        keras.layers.Dense(128, activation='relu'),
        keras.layers.Dense(10,  activation='softmax'),
    ])
    m_cnn3.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
                   metrics=['accuracy'])
    m_cnn3.fit(X_train_4d, y_train, epochs=5, batch_size=128,
               validation_split=0.1, verbose=0)
    _, cnn3_acc = m_cnn3.evaluate(X_test_4d, y_test, verbose=0)

    R.history = dict(h_cnn.history)
    R.accs = [dense_acc, cnn_acc, cnn3_acc]
    R.params = [m_dense.count_params(), m_cnn.count_params(), m_cnn3.count_params()]
    print(f"     Dense baseline: {dense_acc:.4f} ({R.params[0]:,} params)")
    print(f"     2-conv CNN:     {cnn_acc:.4f} ({R.params[1]:,} params)")
    print(f"     3-conv CNN:     {cnn3_acc:.4f} ({R.params[2]:,} params)")
    return R


def show_digit(ax, P, img, colour):
    ax.imshow(img, cmap=P.cmap_ink, interpolation='nearest')
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(colour); s.set_linewidth(1.6)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 1 — Why Dense Fails on Images
# ═════════════════════════════════════════════════════════════════════════════

def draw_image_vs_flat(P, R):
    """The same digit as a 2D grid and as a vector of 784 bars."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.75), layout="constrained",
                             gridspec_kw={'width_ratios': [1, 1.75]})
    show_digit(axes[0], P, R.img, P.c2)
    axes[0].set_title(f'What you see:\n28 × 28 image (digit: {R.digit})', fontsize=10.5)

    axes[1].bar(range(784), R.flat, width=1.0, color=P.c1, edgecolor='none')
    axes[1].set_title('What Dense sees:\n784 numbers, no spatial relationship', fontsize=10.5)
    axes[1].set_xlabel('pixel index (0 → 783)')
    axes[1].set_ylabel('pixel value')
    axes[1].set_xlim(0, 784)
    axes[1].set_ylim(0, 1.05)
    axes[1].grid(False, axis='x')
    finish(fig, "cnn_image_vs_flat", P)


def draw_dense_vs_cnn_params(P, R):
    """Parameter cost of the two layers."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.5), layout="constrained")
    labels = ['Dense(128)\non flat 784', 'Conv2D(32, 3×3)\non 28×28×1']
    counts = [(784 * 128) + 128, (3 * 3 * 1 * 32) + 32]
    ax.bar(labels, counts, color=[P.faint, P.c1], width=0.55)
    for i, c in enumerate(counts):
        ax.text(i, c + 2000, f'{c:,}', ha='center', va='bottom', fontsize=15,
                fontweight='bold')
    ax.set_ylabel('trainable parameters')
    ax.set_ylim(0, max(counts) * 1.15)
    ax.set_yticks([0, 25000, 50000, 75000, 100000],
                  ['0', '25,000', '50,000', '75,000', '100,000'])
    ax.tick_params(axis='x', labelsize=11, labelcolor=P.text, length=0)
    ax.grid(False, axis='x')
    ratio = counts[0] / counts[1]
    ax.text(1, 62500, f'Dense uses {ratio:.0f}×\nmore parameters',
            ha='center', va='center', fontsize=13, color=P.s1, fontweight='bold')
    finish(fig, "cnn_dense_vs_cnn_params", P)


def draw_shuffled_pixels(P, R):
    """The original digit and the same pixels in shuffled positions."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.55), layout="constrained")
    np.random.seed(42)
    perm = np.random.permutation(784)
    show_digit(axes[0], P, R.img, P.c2)
    axes[0].set_title(f'Original: humans see "{R.digit}"', fontsize=11.5)
    show_digit(axes[1], P, R.flat[perm].reshape(28, 28), P.c1)
    axes[1].set_title('Same pixels, shuffled positions', fontsize=11.5)
    fig.supxlabel('Trained on either version, Dense scores about the same',
                  fontsize=11.5, color=P.text)
    finish(fig, "cnn_shuffled_pixels", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 2 — Conv2D and MaxPooling2D
# ═════════════════════════════════════════════════════════════════════════════

def draw_filter_slide(P, R):
    """A 3×3 filter on a 6×6 input, three positions."""
    fig, ax = canvas(3.25)
    cell, base = 0.37, 0.68

    def grid(x0, values, fill, middle, marked=()):
        rows, cols = values.shape
        top = middle + rows * cell / 2
        for i in range(rows):
            for j in range(cols):
                colour = dict(marked).get((i, j))
                ax.add_patch(Rectangle((x0 + j * cell, top - (i + 1) * cell), cell, cell,
                                       facecolor=P.soft(colour, 0.28) if colour else fill(values[i, j]), edgecolor=P.line_strong, lw=0.8))
                ax.text(x0 + (j + 0.5) * cell, top - (i + 0.5) * cell, str(values[i, j]).replace('-', '−'),
                        ha='center', va='center', fontsize=10.5,
                        fontweight='bold' if colour else 'normal')
        return top

    def frame(x0, top, i, j, n, colour):
        ax.add_patch(Rectangle((x0 + j * cell, top - (i + n) * cell), n * cell, n * cell,
                               facecolor='none', edgecolor=colour, lw=2.8, zorder=5))

    np.random.seed(3)
    input_vals = np.random.randint(0, 10, (6, 6))
    filt_vals = np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]])
    # real result of the convolution (bias = 0), so readers can check the numbers
    out_vals = np.array([[(input_vals[i:i + 3, j:j + 3] * filt_vals).sum()
                          for j in range(4)] for i in range(4)])
    middle = base + 3 * cell
    # three positions of the filter, and the output cell each one gives
    positions = [((0, 0), P.c1), ((1, 2), P.c2), ((3, 3), P.c3)]
    x_in, x_f, x_out = 0.22, 3.09, 4.90
    top_in = grid(x_in, input_vals, lambda v: P.soft(P.dim, 0.04 + v * 0.035), middle)
    top_f = grid(x_f, filt_vals, lambda v: P.soft(P.c4, 0.24), middle)
    top_out = grid(x_out, out_vals, lambda v: P.soft(P.dim, 0.06), middle, positions)
    ax.text(x_in + 3 * cell, top_in + 0.12, '6 × 6 input', ha='center', fontsize=11, fontweight='bold')
    ax.text(x_f + 1.5 * cell, top_f + 0.12, '3 × 3 filter\n(shared weights)', ha='center',
            fontsize=11, fontweight='bold', linespacing=1.3)
    ax.text(x_out + 2 * cell, top_out + 0.12, '4 × 4 output map', ha='center', fontsize=11, fontweight='bold')
    for (i, j), colour in positions:
        frame(x_in, top_in, i, j, 3, colour)
        frame(x_out, top_out, i, j, 1, colour)
    ax.text((x_in + 6 * cell + x_f) / 2, middle, '×', ha='center', va='center', fontsize=19, color=P.dim)
    ax.text((x_f + 3 * cell + x_out) / 2, middle, '=', ha='center', va='center', fontsize=19, color=P.dim)
    ax.text(WIDTH / 2, 0.30, 'each output cell = sum of (filter weights × 3×3 patch) + bias   (bias = 0 here)',
            ha='center', va='center', fontsize=10.5, color=P.dim)
    finish(fig, "cnn_filter_slide", P)


def draw_max_pooling(P, R):
    """MaxPooling 2×2 on a 4×4 example."""
    fig, ax = canvas(2.95)
    in_vals = np.array([[1, 3, 2, 4],
                        [2, 0, 1, 3],
                        [0, 2, 3, 1],
                        [1, 0, 0, 3]])
    block = [P.c1, P.c2, P.c3, P.c4]     # top left, top right, bottom left, bottom right
    cell, x0, top = 0.56, 0.35, 2.45
    for i in range(4):
        for j in range(4):
            colour = block[(i // 2) * 2 + j // 2]
            biggest = in_vals[i, j] == in_vals[i // 2 * 2:i // 2 * 2 + 2, j // 2 * 2:j // 2 * 2 + 2].max()
            ax.add_patch(Rectangle((x0 + j * cell, top - (i + 1) * cell), cell, cell,
                                   facecolor=P.soft(colour, 0.24), edgecolor=P.card, lw=1.6))
            ax.text(x0 + (j + 0.5) * cell, top - (i + 0.5) * cell, str(in_vals[i, j]),
                    ha='center', va='center', fontsize=15,
                    fontweight='bold' if biggest else 'normal', color=P.text if biggest else P.dim)
    for k, colour in enumerate(block):
        ax.add_patch(Rectangle((x0 + (k % 2) * 2 * cell + 0.02, top - (k // 2 + 1) * 2 * cell + 0.02),
                               2 * cell - 0.04, 2 * cell - 0.04, facecolor='none', edgecolor=colour, lw=2.2))
    ax.text(x0 + 2 * cell, top + 0.14, '4 × 4 input', ha='center', fontsize=12, fontweight='bold')

    mid = top - 2 * cell
    arrow(ax, P, (2.85, mid), (4.25, mid), lw=2.2)
    ax.text(3.55, mid + 0.14, 'MaxPool(2,2)', ha='center', fontsize=12, fontweight='bold')
    ax.text(3.55, mid - 0.14, 'keep max\nof each block', ha='center', va='top', fontsize=11, color=P.dim)

    out_vals, big, ox = np.array([[3, 4], [2, 3]]), 0.80, 4.55
    for k, colour in enumerate(block):
        i, j = k // 2, k % 2
        ax.add_patch(Rectangle((ox + j * big + 0.02, mid + (0 - i) * big + 0.02), big - 0.04, big - 0.04,
                               facecolor=P.soft(colour, 0.24), edgecolor=colour, lw=2.2))
        ax.text(ox + (j + 0.5) * big, mid + (0.5 - i) * big, str(out_vals[i, j]),
                ha='center', va='center', fontsize=20, fontweight='bold')
    ax.text(ox + big, mid + big + 0.14, '2 × 2 output', ha='center', fontsize=12, fontweight='bold')
    finish(fig, "cnn_max_pooling", P)


def draw_shape_trace(P, R):
    """The shapes along Conv → Pool → Conv → Pool."""
    fig, ax = canvas(1.75)
    stages = [
        ("Input\n(28, 28, 1)",        P.faint, "greyscale\nimage"),
        ("Conv2D(32)\n(26, 26, 32)",  P.c2,    "28 − 3 + 1 = 26\n32 filters"),
        ("MaxPool(2,2)\n(13, 13, 32)", P.c4,   "26 / 2 = 13\nhalf the size"),
        ("Conv2D(64)\n(11, 11, 64)",  P.c2,    "13 − 3 + 1 = 11\n64 filters"),
        ("MaxPool(2,2)\n(5, 5, 64)",  P.c4,    "11 / 2 = 5.5 → 5\nrounded down"),
    ]
    w, step = 1.12, 1.33
    for i, (label, colour, note) in enumerate(stages):
        x = 0.64 + i * step
        box(ax, P, x, 1.22, w, 0.80, label, colour)
        ax.text(x, 0.40, note, ha='center', va='center', fontsize=10, color=P.dim, linespacing=1.35)
        if i:
            arrow(ax, P, (x - step + w / 2, 1.22), (x - w / 2, 1.22))
    finish(fig, "cnn_shape_trace", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 3 — Build and Train a Full CNN
# ═════════════════════════════════════════════════════════════════════════════

def draw_full_architecture(P, R):
    """The full CNN: the feature extractor above, the classifier head below."""
    fig, ax = canvas(3.75)
    w, h, step = 1.02, 0.52, 1.25

    def panel(x, y, height, width, title):
        ax.add_patch(FancyBboxPatch((x, y), width, height,
                                    boxstyle="round,pad=0,rounding_size=0.10",
                                    facecolor=P.soft(P.dim, 0.05), edgecolor=P.line, lw=1))
        ax.text(x + 0.18, y + height - 0.25, title, va='center', fontsize=11.5, fontweight='bold')

    def row(x0, y, layers):
        for i, (label, shape, colour) in enumerate(layers):
            x = x0 + i * step
            box(ax, P, x, y, w, h, label, colour, size=10)
            ax.text(x, y - h / 2 - 0.17, shape, ha='center', va='center', fontsize=10, color=P.dim)
            if i:
                arrow(ax, P, (x - step + w / 2, y), (x - w / 2, y))

    panel(0.08, 2.05, 1.62, WIDTH - 0.16, 'feature extractor (convolutional)')
    panel(0.50, 0.08, 1.62, 3.90, 'classifier head (Dense)')
    row(0.80, 2.80, [("Input",      "(28, 28, 1)",  P.faint),
                     ("Conv2D(32)", "(26, 26, 32)", P.c2),
                     ("MaxPool",    "(13, 13, 32)", P.c4),
                     ("Conv2D(64)", "(11, 11, 64)", P.c2),
                     ("MaxPool",    "(5, 5, 64)",   P.c4)])
    row(1.20, 0.83, [("Flatten",    "(1600,)",      P.c1),
                     ("Dense(128)", "(128,)",       P.c3),
                     ("Dense(10)",  "(10,)",        P.c3)])
    # from the last pooling layer back to the first box of the second row
    last = 0.80 + 4 * step
    ax.plot([last, last, 0.20, 0.20], [2.24, 1.87, 1.87, 0.83], color=P.dim, lw=1.6,
            solid_joinstyle='round')
    arrow(ax, P, (0.19, 0.83), (1.20 - w / 2, 0.83))
    finish(fig, "cnn_full_architecture", P)


def draw_training_curves(P, R):
    """The real training curves of the 2-conv CNN."""
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.1), layout="constrained")
    H = R.history
    ep = range(1, len(H['loss']) + 1)
    for ax, key, title, where in [(axes[0], 'loss', 'Loss', 'upper right'),
                                  (axes[1], 'accuracy', f'Accuracy (final test: {R.accs[1]:.3f})', 'lower right')]:
        ax.plot(ep, H[key], '-o', color=P.c1, label='train')
        ax.plot(ep, H['val_' + key], '--s', color=P.c2, label='validation')
        ax.set_xlabel('epoch')
        ax.set_xticks(list(ep))
        ax.set_title(title, fontsize=11.5)
        ax.legend(loc=where, fontsize=10.5)
    axes[0].set_ylim(bottom=0)
    axes[1].set_ylim(0.70, 1.005)
    finish(fig, "cnn_training_curves", P)


def draw_cnn_vs_dense(P, R):
    """Test accuracy of the three models, with their parameter counts."""
    fig, ax = plt.subplots(figsize=(WIDTH, 3.7), layout="constrained")
    names = ['Dense baseline\n3 epochs', '2-conv CNN\n5 epochs', '3-conv CNN\n5 epochs']
    names = [f'{n}\n{p:,} params' for n, p in zip(names, R.params)]
    ax.bar(names, R.accs, color=[P.faint, P.c1, P.c2], width=0.62)
    for i, a in enumerate(R.accs):
        ax.text(i, a + 0.002, f'{a:.4f}', ha='center', va='bottom', fontsize=14, fontweight='bold')
    ax.set_ylabel('MNIST test accuracy\n(axis starts at 0.85)')
    ax.set_ylim(0.85, 1.0)
    ax.tick_params(axis='x', labelsize=10.5, labelcolor=P.text, length=0)
    ax.grid(False, axis='x')
    finish(fig, "cnn_vs_dense_accuracy", P)


# ═════════════════════════════════════════════════════════════════════════════
# LECTURE 4 — Malware Visualisation
# ═════════════════════════════════════════════════════════════════════════════

def lab_families():
    """The four invented patterns, with the same numbers as task 3 of the lab."""
    rng = np.random.RandomState(42)
    rng.randint(0, 256, 1024, dtype=np.uint8)          # task 1 of the lab draws these first
    ransomware = np.block([[np.zeros((16, 16)), 255 * np.ones((16, 16))],
                           [200 * np.ones((16, 16)), 50 * np.ones((16, 16))]])
    worm = np.outer(np.linspace(0, 255, 32), np.ones(32))
    trojan = rng.randint(0, 256, (32, 32)).astype(float)
    band = np.array([0, 64, 128, 192, 255, 192, 128, 64] * 4)
    return [("Ransomware", ransomware), ("Worm", worm), ("Trojan", trojan),
            ("Rootkit", np.tile(band, (32, 1)))]


def draw_malware_families(P, R):
    """Four invented patterns. Byte 0 is black and byte 255 is white, as the
    lecture says, so these four keep their own grey scale in both looks and
    stand on a panel."""
    fig, ax = canvas(2.02)
    ax.add_patch(FancyBboxPatch((0.03, 0.03), WIDTH - 0.06, 1.96,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                facecolor=P.soft(P.dim, 0.08), edgecolor=P.line, lw=1))
    side, step = 1.44, 1.58
    for i, (name, im) in enumerate(lab_families()):
        x, y = 0.21 + i * step, 0.18
        ax.imshow(im, cmap='gray', interpolation='nearest', vmin=0, vmax=255,
                  extent=(x, x + side, y, y + side), zorder=3)
        ax.add_patch(Rectangle((x, y), side, side, fill=False, edgecolor=P.line_strong, lw=1, zorder=4))
        ax.text(x + side / 2, 1.73, name, ha='center', fontsize=12, fontweight='bold')
    ax.set_xlim(0, WIDTH); ax.set_ylim(0, 2.02); ax.set_aspect('auto')
    finish(fig, "cnn_malware_families", P)


DRAWINGS = [draw_image_vs_flat, draw_dense_vs_cnn_params, draw_shuffled_pixels,
            draw_filter_slide, draw_max_pooling, draw_shape_trace,
            draw_full_architecture, draw_training_curves, draw_cnn_vs_dense,
            draw_malware_families]

if __name__ == "__main__":
    results = compute()
    for P in each_look():
        for draw in DRAWINGS:
            draw(P, results)
    print(f"\n{len(DRAWINGS)} CNN visuals written to portal/static/lecture_assets/, each in two looks")
