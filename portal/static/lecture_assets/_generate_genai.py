"""
Generate the pictures of the GenAI lectures (Stage 4), each one twice:
"x.png" for the light look of the site and "x.dark.png" for the dark look.

    venv\\Scripts\\python.exe portal\\static\\lecture_assets\\_generate_genai.py

Uses real data sources where possible:
  - tiktoken (cl100k_base, GPT-4) for actual tokenisation (without it: the
    recorded result of the same call)
  - sentence-transformers all-MiniLM-L6-v2 for real sentence embeddings
  - cosine similarity from sklearn

Pictures by session (all named gn_*.png):
  4.1 How LLMs Work: tokenisation, embeddings, attention, pretraining
  4.2 HuggingFace:   zero-shot, sentence embeddings, semantic search
  4.3 LLM API:       first call, system prompts, structured output, conversation
  4.4 RAG:           chunking, retrieval, full pipeline
The two vector database pictures come from _generate_vector_db.py.

Colours and saving come from _look.py. The numbers are computed once, at the
top; each draw_* function then draws one picture in one look.
"""
import os
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
import textwrap
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from _look import OUT, each_look, save

WIDTH = 6.6          # inches: 920 px, the widest a picture is shown
MONO = "DejaVu Sans Mono"


# ============================================================
# Helpers
# ============================================================

def canvas(height):
    """An empty drawing area for a diagram.

    One unit is a tenth of an inch: x runs from 0 to 66, y from 0 at the TOP
    to `height` at the bottom. A 10 pt letter is about 0.8 units wide and a
    line of 10 pt text about 1.7 units high.
    """
    fig = plt.figure(figsize=(WIDTH, height / 10))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, WIDTH * 10)
    ax.set_ylim(height, 0)
    ax.axis("off")
    return fig, ax


def ink(P, colour):
    """The readable text colour that belongs to a series colour."""
    return {P.c1: P.s1, P.c2: P.info, P.c3: P.s4, P.c4: P.warn}.get(colour, colour)


def box(ax, P, x, y, w, h, colour, fill=0.14, lw=1.6, dashed=False):
    """A rounded box with a soft fill and a border in the same colour."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0",
        facecolor=P.soft(colour, fill), edgecolor=colour, linewidth=lw,
        linestyle="--" if dashed else "-"))


def put(ax, x, y, text, colour, size=10.5, bold=False, mono=False, ha="center", va="center"):
    extra = {"family": MONO} if mono else {}
    return ax.text(x, y, text, color=colour, fontsize=size, ha=ha, va=va,
                   fontweight="bold" if bold else "normal", linespacing=1.3, **extra)


def arrow(ax, colour, start, end, lw=1.8, head=13):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=head,
                                 color=colour, linewidth=lw, shrinkA=0, shrinkB=0))


def ink_on(P, rgb):
    """The text colour of the look (text or card) that reads best on rgb."""
    def light(c):
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in to_rgb(c)]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

    def contrast(a, b):
        hi, lo = sorted((light(a), light(b)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)
    return max((P.text, P.card), key=lambda c: contrast(c, rgb))


def heat(ax, P, values, size, bold_from=None):
    """A heat map from 0 to 1 with the number written in every cell."""
    cmap = P.cmap(P.c1)
    ax.imshow(values, cmap=cmap, vmin=0, vmax=1)
    n, m = values.shape
    for i in range(n):
        for j in range(m):
            v = values[i, j]
            put(ax, j, i, f"{v:.2f}", ink_on(P, cmap(float(np.clip(v, 0, 1)))[:3]), size,
                bold=bold_from is not None and v > bold_from)
    # thin gaps between the cells, in the colour of the card
    ax.set_xticks(np.arange(0.5, m - 1), minor=True)
    ax.set_yticks(np.arange(0.5, n - 1), minor=True)
    ax.grid(False)
    ax.grid(True, which="minor", color=P.card, linewidth=1.5)
    ax.tick_params(which="both", length=0)
    ax.set_aspect("auto")
    for side in ax.spines.values():
        side.set_visible(False)


# ============================================================
# Data (computed once, used for both looks)
# ============================================================

sentence = "Investigate the ransomware payload immediately"
try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base")
    ids = enc.encode(sentence)
    toks = [enc.decode([i]) for i in ids]
    print(f"  real GPT-4 tokeniser: {len(ids)} tokens for {sentence!r}")
except Exception as err:      # tiktoken is not in portal/requirements.txt, or its vocabulary cannot be loaded
    # the result of the call above, recorded when tiktoken was at hand
    toks = ["Invest", "igate", " the", " ransom", "ware", " payload", " immediately"]
    ids = [34976, 65056, 279, 58686, 1698, 7885, 7214]
    print(f"  tiktoken is not available ({type(err).__name__}): using the recorded tokens")

print("  loading sentence-transformers model ...")
from sentence_transformers import SentenceTransformer
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity
from scipy.interpolate import PchipInterpolator

st_model = SentenceTransformer("all-MiniLM-L6-v2")

# Words for the embedding map (each one is embedded as its own "sentence")
embed_words = [
    ("malicious", "threat"),
    ("suspicious", "threat"),
    ("attack", "threat"),
    ("breach", "threat"),
    ("exploit", "threat"),
    ("firewall", "network"),
    ("router", "network"),
    ("packet", "network"),
    ("traffic", "network"),
    ("port", "network"),
    ("the", "function"),
    ("a", "function"),
    ("of", "function"),
    ("and", "function"),
    ("apple", "food"),
    ("pizza", "food"),
    ("bread", "food"),
    ("coffee", "food"),
]
words = [w for w, _ in embed_words]
groups = [g for _, g in embed_words]
print(f"  encoding {len(words)} words for the embedding map ...")
pca = PCA(n_components=2, random_state=42)
W2 = pca.fit_transform(st_model.encode(words))
print(f"  the 2D picture keeps {pca.explained_variance_ratio_.sum():.0%} of the variance")

word_pairs = [
    ("virus", "malware", "related"),
    ("malware", "ransomware", "related"),
    ("malware", "malicious", "related"),
    ("detected", "identified", "related"),
    ("malicious", "suspicious", "related"),
    ("malicious", "benign", "opposite"),
    ("malicious", "the", "unrelated"),
    ("detected", "pizza", "unrelated"),
    ("malware", "pizza", "unrelated"),
]
print(f"  computing cosine similarity for {len(word_pairs)} pairs ...")
scores = [float(cosine_similarity(st_model.encode([a]), st_model.encode([b]))[0, 0])
          for a, b, _ in word_pairs]

sec_sentences = [
    "Outbound connection to suspicious IP after powershell",
    "Powershell launched with encoded command from word.exe",
    "User logged in from new location",
    "DNS query to known C2 domain detected",
    "Multiple failed login attempts in 60 seconds",
    "Order shipped via FedEx to your address",
]
print(f"  encoding {len(sec_sentences)} security sentences ...")
sim_matrix = cosine_similarity(st_model.encode(sec_sentences))

# Attention weights written by hand (the same matrix as in the lab)
words_attn = ["the", "firewall", "blocked", "malicious", "connection"]
A = np.array([
    [0.80, 0.10, 0.05, 0.03, 0.02],
    [0.15, 0.65, 0.10, 0.05, 0.05],
    [0.03, 0.45, 0.00, 0.28, 0.24],
    [0.02, 0.08, 0.12, 0.70, 0.08],
    [0.04, 0.12, 0.30, 0.25, 0.29],
])

# Pretraining loss: an illustration, not a measured run. The points are the
# same ones that the Pretraining step of the site shows (step_08.html).
loss_points = [(1e6, 7.2), (1e8, 4.6), (1e9, 3.4), (1e11, 2.3), (1e13, 1.7)]
tokens_log = np.linspace(6, 13, 400)
loss_curve = PchipInterpolator([np.log10(x) for x, _ in loss_points],
                               [y for _, y in loss_points])(tokens_log)
final_loss = 1.7


# ============================================================
# 4.1: How LLMs Work
# ============================================================

def draw_tokenisation_pipeline(P):
    """Text -> tokens -> IDs -> embeddings."""
    fig, ax = canvas(33)
    # pieces of one word share a colour
    colours = [P.c1, P.c1, P.c2, P.c3, P.c3, P.c4, P.dim]
    put(ax, 0.5, 1.6, "1. Raw text", P.text, 11.5, bold=True, ha="left")
    box(ax, P, 0.5, 3.2, 65, 4.6, P.dim, 0.10)
    put(ax, 33, 5.5, f'"{sentence}"', P.text, 11.5, mono=True)

    put(ax, 0.5, 10.9, "2. Tokens (subword pieces)", P.text, 11.5, bold=True, ha="left")
    put(ax, 0.5, 20.4, "3. Token IDs (integers from a 100k vocabulary)", P.text, 11.5,
        bold=True, ha="left")
    put(ax, 0.5, 27.4, "4. Embedding lookup → vectors fed to the transformer", P.text, 11.5,
        bold=True, ha="left")
    gap = 0.8
    pad = (65 - gap * (len(toks) - 1) - 0.885 * sum(map(len, toks))) / len(toks)
    x = 0.5
    for t, tid, colour in zip(toks, ids, colours):
        w = 0.885 * len(t) + pad
        box(ax, P, x, 12.6, w, 4.8, colour, 0.22)
        put(ax, x + w / 2, 15, t, P.text, 10.5, bold=True, mono=True)
        put(ax, x + w / 2, 23.2, f"{tid:,}", ink(P, colour), 10.5, bold=True, mono=True)
        put(ax, x + w / 2, 30.4, "[ … ]", ink(P, colour), 10.5, bold=True, mono=True)
        x += w + gap
    save(fig, "gn_tokenisation_pipeline", P)


def draw_subword_split(P):
    """The same word split three ways. un + happy is the real GPT-4 split."""
    fig, ax = canvas(29)
    word = "unhappy"
    strategies = [
        ("Character-level", list(word), P.dim,
         "vocab ~100; long sequences,\nno semantic units"),
        ("Word-level", [word], P.c1,
         "vocab 50K+; fails on unseen\nwords (→ <UNK>)"),
        ("Subword (BPE / GPT-4)", ["un", "happy"], P.c2,
         "vocab 50K-200K; compact,\nhandles new words"),
    ]
    for i, (name, parts, colour, why) in enumerate(strategies):
        y = 0.5 + i * 10
        put(ax, 0.5, y + 1.4, name, ink(P, colour), 12, bold=True, ha="left")
        put(ax, 0.5, y + 5.1, why, P.dim, 10.5, ha="left")
        x = 30
        for p in parts:
            w = 4.3 if len(p) == 1 else 1.05 * len(p) + 3
            box(ax, P, x, y + 1, w, 5.2, colour, 0.22)
            put(ax, x + w / 2, y + 3.55, p, P.text, 13, bold=True, mono=True)
            x += w + 0.7
        if i < 2:
            ax.plot([0.5, 65.5], [y + 8.3] * 2, color=P.line, lw=1)
    save(fig, "gn_subword_split", P)


def draw_embedding_space(P):
    """Real sentence embeddings, projected to 2D."""
    look = {"threat": (P.bad, "o"), "network": (P.c2, "s"),
            "function": (P.dim, "D"), "food": (P.c4, "^")}
    fig, ax = plt.subplots(figsize=(WIDTH, 5.0))
    for grp, (colour, marker) in look.items():
        mask = [g == grp for g in groups]
        ax.scatter(W2[mask, 0], W2[mask, 1], s=95 if marker != "D" else 70, color=colour,
                   marker=marker, edgecolor=P.card, linewidth=1.2, zorder=3, label=grp)
    # words whose label would run into a neighbour get their own place
    label_pos = {"attack": (-9, 4, "right"), "coffee": (-9, 0, "right"),
                 "bread": (8, -12, "left"), "router": (8, -13, "left"),
                 "packet": (-2, 9, "center"), "and": (8, -12, "left"),
                 "a": (-9, -4, "right"), "apple": (-9, -5, "right"),
                 "malicious": (-9, 6, "right")}
    for (x, y), w in zip(W2, words):
        dx, dy, ha = label_pos.get(w, (8, 4, "left"))
        ax.annotate(w, (x, y), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, fontsize=11, color=P.text)
    ax.margins(x=0.10, y=0.09)
    ax.set_xlabel("PC 1")
    ax.set_ylabel("PC 2")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, fontsize=11,
              handletextpad=0.2, columnspacing=1.6)
    save(fig, "gn_embedding_space", P)


def draw_cosine_pairs(P):
    """Real cosine similarities for word pairs."""
    colour = {"related": P.c1, "opposite": P.c2, "unrelated": P.dim}
    fig, ax = plt.subplots(figsize=(WIDTH, 4.5))
    fig.subplots_adjust(left=0.30, right=0.97)
    ypos = np.arange(len(word_pairs))[::-1]
    for kind in ["related", "opposite", "unrelated"]:
        sel = [i for i, p in enumerate(word_pairs) if p[2] == kind]
        ax.barh([ypos[i] for i in sel], [scores[i] for i in sel], height=0.66,
                color=colour[kind], linewidth=0, label=kind)
    for y, s in zip(ypos, scores):
        ax.text(s + 0.014, y, f"{s:.2f}", va="center", fontsize=11, color=P.text,
                fontweight="bold")
    ax.set_yticks(ypos)
    ax.set_yticklabels([f"{a} / {b}" for a, b, _ in word_pairs], fontsize=11, color=P.text)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 1)
    ax.set_xlabel("cosine similarity  (1 = same direction)", fontsize=11)
    ax.grid(False, axis="y")
    ax.legend(loc="lower right", fontsize=11)
    save(fig, "gn_cosine_pairs", P)


def draw_attention_matrix(P):
    """Toy attention heat map, row "blocked" framed in gold."""
    fig, ax = plt.subplots(figsize=(WIDTH, 4.3))
    heat(ax, P, A, 12, bold_from=0.4)
    ax.set_xticks(range(len(words_attn)))
    ax.set_yticks(range(len(words_attn)))
    ax.set_xticklabels(words_attn, fontsize=11, color=P.text)
    ax.set_yticklabels(words_attn, fontsize=11, color=P.text)
    ax.get_yticklabels()[2].set_fontweight("bold")
    ax.add_patch(Rectangle((-0.5, 1.5), 5, 1, fill=False, edgecolor=P.c4,
                           linewidth=3.5, clip_on=False, zorder=5))
    ax.set_xlabel("attended TO →", fontsize=11, labelpad=8)
    ax.set_ylabel("← attended FROM", fontsize=11, labelpad=8)
    save(fig, "gn_attention_matrix", P)


def draw_attention_arrows(P):
    """The sentence with arrows from "blocked" to the other words."""
    fig, ax = canvas(35)
    put(ax, 33, 2.9, 'When the model processes "blocked", it asks every other word:\n'
        '"how much do you matter to me?"', P.text, 11)
    w, gap = 12, 1.375
    mid = [0.25 + i * (w + gap) + w / 2 for i in range(5)]
    for m, word in zip(mid, words_attn):
        hit = word == "blocked"
        box(ax, P, m - w / 2, 7.4, w, 4.8, P.c4 if hit else P.dim, 0.35 if hit else 0.10,
            lw=2.4 if hit else 1.4)
        put(ax, m, 9.8, word, P.text, 11.5, bold=hit)
    bx = mid[2]
    for i, m in enumerate(mid):
        if i == 2:
            continue
        v = A[2, i]
        box(ax, P, m - w / 2, 23.4, w, 6.8, P.c1, 0.10, lw=1.2 + 3 * v)
        put(ax, m, 25.5, words_attn[i], P.text, 11.5)
        put(ax, m, 28.1, f"{v:.2f}", P.s1, 12.5, bold=True)
        end = (m + (0.25 if m < bx else -0.25) * w, 23.0)
        arrow(ax, P.c1, (bx + (m - bx) * 0.10, 12.8), end, lw=0.9 + 7 * v, head=11 + 20 * v)
    put(ax, 33, 32.9, 'attention weights from "blocked" to every other word', P.dim, 10.5)
    save(fig, "gn_attention_arrows", P)


def draw_pretraining_loss_curve(P):
    """Loss against tokens seen, on a log scale (illustration)."""
    fig, ax = plt.subplots(figsize=(WIDTH, 4.5))
    ax.fill_between(10 ** tokens_log, loss_curve, final_loss - 0.2, color=P.c1, alpha=0.12,
                    linewidth=0, zorder=1)
    ax.plot(10 ** tokens_log, loss_curve, color=P.c1, linewidth=2.8, zorder=3)
    ax.set_xscale("log")
    ax.set_xlim(7e5, 2e13)
    ax.set_ylim(0, 12.8)
    ax.minorticks_off()
    ax.set_xlabel("training tokens seen  (log scale)", fontsize=11)
    ax.set_ylabel("cross-entropy loss", fontsize=11)
    waypoints = [(1e6, "frequency learned", (10, 6), "left"),
                 (1e8, "grammar learned", (9, 7), "left"),
                 (1e9, "plausible sentences", (9, 8), "left"),
                 (1e11, "domain coherence", (0, 12), "center"),
                 (1e13, "frontier\nmodel", (7, 11), "right")]
    for x, label, offset, ha in waypoints:
        y = float(np.interp(np.log10(x), tokens_log, loss_curve))
        ax.scatter([x], [y], s=70, color=P.c1, zorder=5, edgecolor=P.card, linewidth=1.6)
        ax.annotate(label, xy=(x, y), xytext=offset, textcoords="offset points", ha=ha,
                    fontsize=11, color=P.text)
    # A uniform guess over a 100k vocabulary has the loss -log(1/100000) = 11.5
    ax.axhline(np.log(100000), color=P.dim, linestyle=(0, (2, 2)), linewidth=1.4)
    ax.text(1e6, np.log(100000) - 0.25, "loss of a random guess over 100k tokens: 11.5",
            fontsize=10.5, color=P.dim, va="top")
    ax.axhline(final_loss, color=P.good, linestyle=(0, (2, 2)), linewidth=1.4)
    ax.text(1e6, 0.72, "lowest loss in this illustration: text is never fully predictable",
            fontsize=10, color=P.good, va="center")
    save(fig, "gn_pretraining_loss_curve", P)


def draw_pretraining_pipeline(P):
    """Raw text -> pretraining -> base model -> fine-tuning -> product model."""
    fig, ax = canvas(34)
    stages = [
        ("Web text,\nbooks,\ncode", "e.g.\n15.6 trillion\ntokens", "no labels", P.c2),
        ("Pretraining", "predict next\ntoken, about\na million\nupdates", "e.g. \\$170M,\n90 days", P.c1),
        ("Base\nmodel", "knows\nlanguage,\ncompletes\nany text", "not yet\na chatbot", P.c4),
        ("Fine-tuning\n+ RLHF", "instruction-\nfollowing,\nsafety,\npersona", "far less\ncompute", P.good),
        ("Product\nmodel", "ChatGPT,\nClaude,\nGemini", "what you\ncall from\nan API", P.dim),
    ]
    w, gap = 11.5, 1.9
    for i, (top, mid, sub, colour) in enumerate(stages):
        x = 0.25 + i * (w + gap)
        box(ax, P, x, 0.5, w, 26, colour, 0.18, lw=1.8)
        put(ax, x + w / 2, 4.4, top, ink(P, colour), 10.5, bold=True)
        put(ax, x + w / 2, 13.2, mid, P.text, 10)
        ax.plot([x + 1.5, x + w - 1.5], [18.7] * 2, color=colour, lw=1, alpha=0.6)
        put(ax, x + w / 2, 22.6, sub, P.text, 10)
        if i < len(stages) - 1:
            arrow(ax, P.dim, (x + w + 0.1, 13.2), (x + w + gap - 0.1, 13.2), head=11)
    put(ax, 33, 30.4, "pretraining is by far the most expensive stage,\n"
        "and the only one you will not do yourself", P.dim, 10.5)
    save(fig, "gn_pretraining_pipeline", P)


# ============================================================
# 4.2: HuggingFace
# ============================================================

def draw_zeroshot_pipeline(P):
    """Input and labels -> NLI scoring -> ranked result."""
    fig, ax = canvas(34)
    box(ax, P, 0.3, 0.5, 21.5, 13.6, P.dim, 0.10)
    put(ax, 11, 2.4, "Input text", P.dim, 11, bold=True)
    put(ax, 11, 8.6, '"Brute force SSH\nattack detected:\n5000 failed logins\n'
        'from 45.33.32.156\nin 2 minutes"', P.text, 10, mono=True)

    box(ax, P, 0.3, 16.2, 21.5, 13.6, P.c1)
    put(ax, 11, 18.1, "Candidate labels", P.s1, 11, bold=True)
    put(ax, 11, 22.8, '"malicious activity"\n"normal traffic"\n"configuration change"',
        P.text, 10, mono=True)
    put(ax, 11, 27.8, "invented at inference time", P.dim, 10)

    box(ax, P, 25.2, 6.6, 14, 17, P.c2)
    put(ax, 32.2, 9.7, "BART-large\nMNLI", P.info, 11.5, bold=True)
    put(ax, 32.2, 16, "for each label,\nask: does the\ntext entail it?", P.text, 10)
    put(ax, 32.2, 21.4, "(NLI model)", P.dim, 10)

    box(ax, P, 42.6, 6.6, 23.1, 17, P.good)
    put(ax, 54.15, 9, "Ranked result", P.good, 11.5, bold=True)
    # real scores of facebook/bart-large-mnli for this text and these labels
    results = [("malicious activity", 0.9868),
               ("configuration change", 0.0088),
               ("normal traffic", 0.0045)]
    for i, (label, score) in enumerate(results):
        y = 13.2 + i * 3.7
        put(ax, 43.4, y, label, P.good if i == 0 else P.text, 10, bold=i == 0, ha="left")
        put(ax, 65, y, f"{score:.4f}", P.good if i == 0 else P.text, 10, bold=i == 0,
            mono=True, ha="right")

    arrow(ax, P.dim, (22.1, 7.8), (24.9, 11.4))
    arrow(ax, P.dim, (22.1, 22.6), (24.9, 19))
    arrow(ax, P.dim, (39.5, 15.1), (42.3, 15.1))
    put(ax, 33, 32.4, "no training required, but check the answers on logs you have labelled yourself",
        P.dim, 10)
    save(fig, "gn_zeroshot_pipeline", P)


def draw_sentence_similarity(P):
    """Real similarity matrix of six sentences."""
    fig, ax = plt.subplots(figsize=(WIDTH, 4.3))
    fig.subplots_adjust(left=0.40, right=0.99, top=0.93, bottom=0.02)
    heat(ax, P, sim_matrix, 11)
    n = len(sec_sentences)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.xaxis.tick_top()
    ax.set_xticklabels([f"#{i + 1}" for i in range(n)], fontsize=11, color=P.text)
    ax.set_yticklabels([textwrap.fill(f"#{i + 1} {s}", 31) for i, s in enumerate(sec_sentences)],
                       fontsize=10, color=P.text)
    ax.tick_params(which="both", length=0)
    save(fig, "gn_sentence_similarity", P)


def draw_search_two_phase(P):
    """Indexing phase and query phase."""
    fig, ax = canvas(31)
    put(ax, 0.5, 1.6, "Phase 1: Indexing", P.info, 12, bold=True, ha="left")
    put(ax, 65.5, 1.6, "offline, once per corpus update", P.dim, 10.5, ha="right")
    box(ax, P, 0.3, 3.8, 16, 7, P.dim, 0.10)
    put(ax, 8.3, 7.3, "Doc 1 … Doc N", P.text, 10.5, mono=True)
    box(ax, P, 20.3, 3.8, 20, 7, P.c2)
    put(ax, 30.3, 7.3, "model.encode(docs)", P.info, 10.5, bold=True, mono=True)
    box(ax, P, 44.3, 3.8, 21.4, 7, P.good)
    put(ax, 55, 5.9, "Embedding matrix", P.good, 11, bold=True)
    put(ax, 55, 8.7, "(N, 384) on disk", P.text, 10, mono=True)
    arrow(ax, P.dim, (16.7, 7.3), (19.9, 7.3))
    arrow(ax, P.dim, (40.7, 7.3), (43.9, 7.3))

    ax.plot([0.5, 65.5], [13.3] * 2, color=P.line_strong, lw=1)

    put(ax, 0.5, 16, "Phase 2: Query", P.s1, 12, bold=True, ha="left")
    put(ax, 65.5, 16, "real-time, every search", P.dim, 10.5, ha="right")
    box(ax, P, 0.3, 18.2, 17, 7, P.dim, 0.10)
    put(ax, 8.8, 21.7, '"how to stop\ncredential theft"', P.text, 10, mono=True)
    box(ax, P, 21.1, 18.2, 14.6, 7, P.c2)
    put(ax, 28.4, 20.3, "encode(query)", P.info, 10.5, bold=True, mono=True)
    put(ax, 28.4, 23.1, "(1, 384)", P.text, 10, mono=True)
    box(ax, P, 39.5, 18.2, 11.2, 7, P.c1)
    put(ax, 45.1, 21.7, "cosine\nvs index", P.s1, 11, bold=True)
    box(ax, P, 54.5, 18.2, 11.2, 7, P.good)
    put(ax, 60.1, 21.7, "top-k\nresults", P.good, 11, bold=True)
    for x0, x1 in [(17.7, 20.7), (36.1, 39.1), (51.1, 54.1)]:
        arrow(ax, P.dim, (x0, 21.7), (x1, 21.7))
    put(ax, 33, 28.6, "phase 1 is the slow step, phase 2 only encodes the query", P.dim, 10.5)
    save(fig, "gn_search_two_phase", P)


def draw_keyword_vs_semantic(P):
    """The same query, two kinds of search."""
    # The six documents of the lab (3_semantic_search) and the real scores of
    # all-MiniLM-L6-v2 for this query. No document text has both words.
    search_hits = [("Mimikatz Credential Theft", 0.4074),
                   ("Phishing Email Analysis", 0.1931),
                   ("Lateral Movement Detection", 0.1570)]
    fig, ax = canvas(34)
    put(ax, 33, 2, 'Query: "how to stop credential theft"', P.text, 11.5, bold=True, mono=True)

    box(ax, P, 0.3, 4.8, 28.5, 28.5, P.bad, 0.10, lw=1.8)
    put(ax, 14.55, 7.4, "Keyword search", P.bad, 12.5, bold=True)
    put(ax, 14.55, 11.6, 'the text must contain\n"credential" and "theft"', P.dim, 10.5)
    put(ax, 14.55, 18.8, "0 of 6 documents", P.bad, 14, bold=True)
    put(ax, 14.55, 27, 'The Mimikatz text says\n"plaintext passwords and\nNTLM hashes".\n'
        'It never says "theft".', P.text, 10.5)

    box(ax, P, 30.6, 4.8, 35.1, 28.5, P.good, 0.10, lw=1.8)
    put(ax, 48.15, 7.4, "Semantic search", P.good, 12.5, bold=True)
    put(ax, 48.15, 11.6, "compares the meaning,\nreturns the best 3", P.dim, 10.5)
    for i, (title, score) in enumerate(search_hits):
        y = 16 + i * 3.1
        colour = P.good if i == 0 else P.text
        put(ax, 31.4, y, f"{i + 1}. {title}", colour, 10.5, bold=i == 0, ha="left")
        put(ax, 65, y, f"{score:.4f}", colour, 10.5, bold=i == 0, mono=True, ha="right")
    put(ax, 48.15, 28, "Places 2 and 3 do not answer\nthe question. Semantic search\n"
        "always returns something.", P.text, 10.5)
    save(fig, "gn_keyword_vs_semantic", P)


# ============================================================
# 4.3: LLM API
# ============================================================

def draw_api_anatomy(P):
    """Request and response of one call."""
    fig, ax = canvas(35)
    box(ax, P, 0.3, 0.5, 25, 34, P.c2, 0.12, lw=1.8)
    put(ax, 12.8, 3, "Your Python code", P.info, 12, bold=True)
    client_lines = [
        "client.chat(",
        '  system="You are...",',
        "  messages=[",
        '    {role: "user",',
        '     content: "..."}',
        "  ],",
        "  max_tokens=200",
        ")",
    ]
    for i, line in enumerate(client_lines):
        put(ax, 2.2, 7.4 + i * 2.6, line, P.text, 10.5, mono=True, ha="left")
    put(ax, 12.8, 31, "→ str (the reply)", P.good, 10.5, bold=True, mono=True)

    box(ax, P, 40.7, 0.5, 25, 34, P.c1, 0.12, lw=1.8)
    put(ax, 53.2, 3, "LLM provider", P.s1, 12, bold=True)
    for y, line in [(7.4, "Receives JSON payload"),
                    (10.9, "Runs the model"),
                    (16.2, "Generates tokens one\nat a time until <eos>\nor max_tokens"),
                    (21.5, "Bills you per token"),
                    (25, "Returns JSON response")]:
        put(ax, 53.2, y, line, P.text, 10.5)
    put(ax, 53.2, 30.6, "stateless: no memory\nof previous calls", P.dim, 10.5)

    arrow(ax, P.dim, (26.2, 14), (39.8, 14), lw=2.4, head=18)
    put(ax, 33, 10.8, "HTTPS\nrequest", P.text, 10.5, bold=True)
    arrow(ax, P.dim, (39.8, 23.4), (26.2, 23.4), lw=2.4, head=18)
    put(ax, 33, 20.2, "HTTPS\nresponse", P.text, 10.5, bold=True)
    save(fig, "gn_api_anatomy", P)


def draw_system_user_assistant(P):
    """The three message roles of one call."""
    roles = [
        ("System", "You are a senior SOC analyst. Be concise.", P.c2,
         "no, the application does not show it"),
        ("User", '"Analyse this log entry: ..."', P.c1, "yes"),
        ("Assistant", "model's reply, shaped by the system prompt above", P.good, "yes"),
    ]
    fig, ax = canvas(31)
    for i, (role, content, colour, visible) in enumerate(roles):
        y = 0.5 + i * 10.9
        box(ax, P, 0.3, y, 65.4, 8, colour, 0.10, lw=1.4)
        box(ax, P, 1.3, y + 1, 13.4, 6, colour, 0.34)
        put(ax, 8, y + 4, role, P.text, 12, bold=True)
        put(ax, 16.4, y + 2.6, content, P.text, 10.5, mono=True, ha="left")
        put(ax, 16.4, y + 5.6, f"visible to user: {visible}", P.dim, 10.5, ha="left")
        if i < len(roles) - 1:
            arrow(ax, P.dim, (33, y + 8.2), (33, y + 10.7), head=12)
    save(fig, "gn_system_user_assistant", P)


def draw_json_pipeline(P):
    """Log -> LLM -> JSON -> SIEM."""
    stages = [
        ("Log entry", '"198 failed\nlogins in 60s\nfrom\n45.33.32.156"', P.dim),
        ("LLM call", "system:\nJSON only\n+ user log", P.c2),
        ("json.loads()", "dict with\nthreat_type,\nseverity, ...", P.c1),
        ("Downstream", "SIEM /\nticket /\nSOAR\nplaybook", P.good),
    ]
    fig, ax = canvas(23)
    w, gap = 13.6, 3.66
    for i, (title, body, colour) in enumerate(stages):
        x = 0.3 + i * (w + gap)
        box(ax, P, x, 0.5, w, 15.5, colour)
        put(ax, x + w / 2, 3, title, ink(P, colour), 11.5, bold=True)
        put(ax, x + w / 2, 10, body, P.text, 10.5, mono=True)
        if i < len(stages) - 1:
            arrow(ax, P.dim, (x + w + 0.35, 8.2), (x + w + gap - 0.35, 8.2))
    put(ax, 33, 19.8, "every step after the LLM is normal Python on a dict:\nno scraping prose",
        P.dim, 10.5)
    save(fig, "gn_json_pipeline", P)


def draw_conversation_growth(P):
    """The message list grows on every turn; the context builds."""
    turns = [1, 2, 3, 4, 5]
    msg_count = [2 * t - 1 for t in turns]
    evidence = ["WORKSTATION-042\nunusual outbound",
                "+ winword.exe starts\npowershell.exe",
                "+ connected to\n185.219.47.33:443"]
    verdicts = ["traffic anomaly,\nno attribution",
                "malicious document,\nprobably from\nphishing",
                "phishing → execution\n→ download or C2"]
    height = 38
    fig, ax = canvas(height)

    put(ax, 13.4, 2.6, "2N − 1 messages\non turn N", P.text, 11, bold=True)
    left = fig.add_axes([5.6 / 66, 5.2 / height, 16.6 / 66, 26.4 / height])
    left.bar(turns, msg_count, color=P.c2, width=0.66, linewidth=0)
    for t, c in zip(turns, msg_count):
        left.text(t, c + 0.15, f"{c}", ha="center", va="bottom", fontsize=11, color=P.text,
                  fontweight="bold")
    left.set_xlabel("turn number")
    left.set_ylabel("messages in the list you send")
    left.set_xticks(turns)
    left.set_yticks([0, 2, 4, 6, 8, 10])
    left.set_ylim(0, 10.6)
    left.grid(False, axis="x")

    put(ax, 45.6, 2.6, "Incident investigation:\nthe context builds", P.text, 11, bold=True)
    for i in range(3):
        y = 6.4 + i * 10.4
        box(ax, P, 25.4, y, 19, 9, P.dim, 0.10, lw=1.4)
        put(ax, 26.2, y + 1.9, f"turn {i + 1}", P.dim, 10, bold=True, ha="left")
        put(ax, 26.2, y + 5.7, evidence[i], P.text, 10, mono=True, ha="left")
        arrow(ax, P.dim, (44.7, y + 4.5), (47.3, y + 4.5), head=11)
        box(ax, P, 47.6, y, 18.1, 9, P.good, 0.14, lw=1.4)
        put(ax, 56.65, y + 4.5, verdicts[i], P.text, 10)
    save(fig, "gn_conversation_growth", P)


# ============================================================
# 4.4: RAG
# ============================================================

def draw_chunking_strategies(P):
    """Three chunking strategies on the same document (65 units = 800 words)."""
    fig, ax = canvas(41)
    x0, full = 0.5, 65.0

    def chunk(x, y, w, colour, label, h=4.0):
        box(ax, P, x + 0.2, y, w - 0.4, h, colour, 0.28, lw=1.3)
        put(ax, x + w / 2, y + h / 2, label, P.text, 10.5, bold=True)

    put(ax, x0, 1.5, "Source: 800-word security article", P.dim, 11.5, bold=True, ha="left")
    ax.add_patch(Rectangle((x0, 3.2), full, 3.4, facecolor=P.soft(P.dim, 0.20),
                           edgecolor=P.dim, linewidth=1.2))
    for i in range(1, 20):
        ax.plot([x0 + i * full / 20] * 2, [3.2, 6.6], color=P.card, lw=1)

    put(ax, x0, 10.2, "Fixed-size (chunk_size=100, no overlap)", P.s1, 11.5, bold=True, ha="left")
    for i in range(8):
        chunk(x0 + i * full / 8, 12, full / 8, P.c1, f"C{i + 1}")

    # 100 words each, a new chunk every 80 words; the last one holds only 80 words
    put(ax, x0, 19.6, "Overlap (chunk_size=100, overlap=20)", P.info, 11.5, bold=True, ha="left")
    for i in range(10):
        x = x0 + i * full * 80 / 800
        w = min(full * 100 / 800, x0 + full - x)
        chunk(x, 21.4 + (4.3 if i % 2 else 0), w, P.c2, f"C{i + 1}")

    put(ax, x0, 33.3, "Sentence-based (~3 sentences per chunk, variable size)", P.s4, 11.5,
        bold=True, ha="left")
    x = x0
    for i, w in enumerate([1.7, 1.0, 1.5, 1.2, 1.8, 0.9, 1.4, 1.5]):   # together 11 parts
        chunk(x, 35.1, w * full / 11, P.c3, f"C{i + 1}")
        x += w * full / 11
    save(fig, "gn_chunking_strategies", P)


def draw_chunk_overlap_detail(P):
    """Close-up of two overlapping chunks."""
    fig, ax = canvas(31)
    put(ax, 31.4, 1.5, "shared words 81–100", P.warn, 11.5, bold=True)
    arrow(ax, P.warn, (31.4, 2.9), (31.4, 4.9), lw=1.6, head=12)

    # Chunk 1: words 1-100, the last 20 marked in gold
    box(ax, P, 0.3, 5.2, 37.3, 8.6, P.c2, 0.20)
    ax.add_patch(Rectangle((25.2, 5.2), 12.4, 8.6, facecolor=P.soft(P.c4, 0.45),
                           edgecolor=P.c4, linewidth=2.2))
    put(ax, 1.5, 7.6, "Chunk 1  (words 1–100)", P.info, 11.5, bold=True, ha="left")
    put(ax, 31.4, 9.6, "detection of\nLSASS access", P.text, 10, mono=True)

    # Chunk 2: words 81-180, starts where the shared part starts
    for x in (25.2, 37.6):
        ax.plot([x, x], [13.8, 16.6], color=P.c4, lw=1.6, ls=(0, (2, 2)))
    box(ax, P, 25.2, 16.6, 40.5, 8.6, P.c1, 0.20)
    put(ax, 26.4, 18.7, "Chunk 2  (words 81–180)", P.s1, 11.5, bold=True, ha="left")
    put(ax, 26.4, 22.4, "detection of LSASS access\nrelies on Sysmon Event ID 10 ...", P.text, 10.5,
        mono=True, ha="left")
    put(ax, 33, 28.4, "The sentence is cut in Chunk 1 and lives intact inside Chunk 2.", P.dim, 10.5)
    save(fig, "gn_chunk_overlap_detail", P)


def draw_rag_pipeline(P):
    """Retrieve, augment, generate."""
    fig, ax = canvas(43)
    box(ax, P, 0.3, 0.5, 15, 10, P.dim, 0.10)
    put(ax, 7.8, 2.7, "User question", P.dim, 10.5, bold=True)
    put(ax, 7.8, 7, '"How do I\ndetect\nMimikatz?"', P.text, 10, mono=True)

    box(ax, P, 18.7, 0.5, 21, 10, P.c2)
    put(ax, 29.2, 2.9, "1. Retrieve", P.info, 12, bold=True)
    put(ax, 29.2, 7.1, "encode(query) →\ncosine vs index", P.text, 10.5, mono=True)

    box(ax, P, 43.1, 0.5, 22.6, 10, P.c1)
    put(ax, 54.4, 2.9, "2. Augment", P.s1, 12, bold=True)
    put(ax, 54.4, 7.1, "inject top-k chunks into\nsystem prompt CONTEXT:", P.text, 10)

    box(ax, P, 18.7, 13.6, 21, 10.6, P.dim, 0.10, lw=1.4)
    put(ax, 29.2, 15.6, "Vector index", P.dim, 10.5, bold=True)
    put(ax, 29.2, 20.3, "\n".join(f"chunk {i}: [...] vector" for i in (1, 2, 3)), P.text, 10,
        mono=True)

    box(ax, P, 18.7, 27.3, 47, 7.4, P.good, 0.14, lw=1.8)
    put(ax, 42.2, 29.2, "3. Generate", P.good, 12, bold=True)
    put(ax, 42.2, 32.3, "LLM answers using ONLY the injected context", P.text, 10.5)

    box(ax, P, 18.7, 37, 47, 5.6, P.good, 0.0, lw=1.4, dashed=True)
    put(ax, 42.2, 39.8, '"To detect Mimikatz, monitor LSASS memory\naccess via Sysmon Event ID 10..."',
        P.text, 10)
    put(ax, 17.7, 39.8, "grounded\nanswer", P.good, 10.5, bold=True, ha="right")

    arrow(ax, P.dim, (15.6, 5.5), (18.4, 5.5))
    arrow(ax, P.dim, (40, 5.5), (42.8, 5.5))
    arrow(ax, P.dim, (29.2, 10.8), (29.2, 13.3))
    arrow(ax, P.dim, (54.4, 10.8), (54.4, 27))
    arrow(ax, P.dim, (42.2, 34.9), (42.2, 36.8), head=11)
    save(fig, "gn_rag_pipeline", P)


def draw_rag_vs_llm(P):
    """Comparison table."""
    rows = [
        ("Knowledge source", "training data (frozen)", "your KB (updateable)"),
        ("Hallucination risk", "higher", "lower (grounded)"),
        ("Cites sources", "no", "can be instructed to"),
        ("Answers about new events", "no (cutoff date)", "yes (if KB current)"),
        ("Domain specificity", "general", "as specific as KB"),
    ]
    fig, ax = canvas(31)
    box(ax, P, 44.2, 0.5, 21.5, 30, P.good, 0.10, lw=1.2)
    put(ax, 24, 3, "Pure LLM", P.dim, 12, bold=True, ha="left")
    put(ax, 45.4, 3, "RAG", P.good, 12, bold=True, ha="left")
    for i, (label, llm, rag) in enumerate(rows):
        y = 8.2 + i * 5
        ax.plot([0.5, 65.4], [y - 2.5] * 2, color=P.line_strong if i == 0 else P.line, lw=1)
        put(ax, 0.5, y, label, P.text, 10.5, ha="left")
        put(ax, 24, y, llm, P.dim, 10.5, ha="left")
        put(ax, 45.4, y, rag, P.good, 10.5, bold=True, ha="left")
    save(fig, "gn_rag_vs_llm", P)


PICTURES = [
    draw_tokenisation_pipeline, draw_subword_split, draw_embedding_space, draw_cosine_pairs,
    draw_attention_matrix, draw_attention_arrows, draw_pretraining_loss_curve,
    draw_pretraining_pipeline, draw_zeroshot_pipeline, draw_sentence_similarity,
    draw_search_two_phase, draw_keyword_vs_semantic, draw_api_anatomy,
    draw_system_user_assistant, draw_json_pipeline, draw_conversation_growth,
    draw_chunking_strategies, draw_chunk_overlap_detail, draw_rag_pipeline, draw_rag_vs_llm,
]

for P in each_look():
    for draw in PICTURES:
        draw(P)
    print(f"  {P.look} look: {len(PICTURES)} pictures")
print(f"\n{len(PICTURES)} GenAI pictures, each in two looks, written to {OUT}")
