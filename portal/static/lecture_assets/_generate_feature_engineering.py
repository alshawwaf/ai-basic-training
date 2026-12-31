"""
Generate visuals for the four Feature Engineering lectures (Stage 2.1).
    python portal/static/lecture_assets/_generate_feature_engineering.py

Reproduces the lab dataset (2,000 raw firewall connections) and the derived features
exactly as the four solution_*.py files do.

The numbers are worked out once; then every picture is drawn for the light
look ("x.png") and for the dark look ("x.dark.png"), see _look.py.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from _look import each_look, save

# ── Reproduce the lab raw log (matches every Stage 2.1 solution file) ──────────
np.random.seed(42)
n = 2000
timestamps = pd.date_range('2024-01-15 08:00', periods=n, freq='45min')
off_hours = (timestamps.hour < 9) | (timestamps.hour > 17) | (timestamps.dayofweek > 4)
# Some connections are hostile, and a larger share of them arrive off hours
hostile = np.random.rand(n) < np.where(off_hours, 0.35, 0.15)

def pick(values, p_normal, p_hostile):
    return np.where(hostile, np.random.choice(values, n, p=p_hostile),
                             np.random.choice(values, n, p=p_normal))

protocols = pick(['TCP', 'UDP', 'ICMP'], [0.88, 0.08, 0.04], [0.25, 0.40, 0.35])
dst_ports = pick([80, 443, 22, 3389, 8080, 53], [0.30, 0.40, 0.05, 0.03, 0.10, 0.12],
                                                [0.10, 0.15, 0.25, 0.25, 0.10, 0.15])
durations = np.random.exponential(2, n).round(2)
# Hostile traffic moves faster and sends more than it receives
bytes_sent = (60 + durations * np.random.lognormal(np.where(hostile, 8.7, 8.0), 0.8)).astype(int)
bytes_received = (bytes_sent * np.random.lognormal(np.where(hostile, -0.4, 0.4), 0.8)).astype(int)
packets = 1 + np.random.poisson(durations * np.random.lognormal(np.where(hostile, 2.8, 2.0), 0.6))
# The firewall blocks hostile traffic and gets 5% of its decisions wrong
actions = np.where(hostile ^ (np.random.rand(n) < 0.05), 'BLOCK', 'ALLOW')

src_ips = [f"192.168.{np.random.randint(0,5)}.{np.random.randint(1,254)}"
              if np.random.rand() < 0.7 else
              f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,254)}"
              for _ in range(n)]
dst_ips = [f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.0.{np.random.randint(1,254)}"
              for _ in range(n)]

raw_df = pd.DataFrame({
    'timestamp': timestamps.astype(str),
    'src_ip': src_ips,
    'dst_ip': dst_ips,
    'src_port': np.random.randint(1024, 65535, n),
    'dst_port': dst_ports,
    'protocol': protocols,
    'bytes_sent': bytes_sent,
    'bytes_received': bytes_received,
    'packets': packets,
    'duration_str': [f"{d}s" for d in durations],
    'action': actions
})
raw_df['duration'] = raw_df['duration_str'].str.rstrip('s').astype(float)
raw_df['bytes_per_second'] = np.where(raw_df['duration'] > 0,
                                      raw_df['bytes_sent'] / raw_df['duration'], 0)
raw_df['packet_rate'] = np.where(raw_df['duration'] > 0,
                                 raw_df['packets'] / raw_df['duration'], 0)
raw_df['bytes_ratio'] = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)
raw_df['hour_of_day'] = timestamps.hour
raw_df['day_of_week'] = timestamps.dayofweek
raw_df['is_business_hours'] = ((raw_df['hour_of_day'] >= 9) &
                               (raw_df['hour_of_day'] <= 17) &
                               (raw_df['day_of_week'] < 5)).astype(int)


# ── TASK 4 of lab 3: the same model with both encodings ──────────────────────
def encoding_accuracy():
    df = raw_df[['bytes_sent', 'packets', 'protocol']].copy()
    df['duration'] = raw_df['duration'].clip(0.01)
    df['protocol_label'] = LabelEncoder().fit_transform(df['protocol'])
    ohe = OneHotEncoder(sparse_output=False, drop='first')
    enc = ohe.fit_transform(df[['protocol']])
    enc_df = pd.DataFrame(enc, columns=ohe.get_feature_names_out(['protocol']))
    base = ['bytes_sent', 'packets', 'duration']
    yy = (raw_df['action'] == 'BLOCK').astype(int)
    accs = {}
    for name, X in [('LabelEncoded', df[base + ['protocol_label']]),
                    ('OneHotEncoded', pd.concat([df[base], enc_df], axis=1))]:
        Xtr, Xte, ytr, yte = train_test_split(X, yy, test_size=0.2, random_state=42)
        m = LogisticRegression(max_iter=1000).fit(Xtr, ytr)
        accs[name] = accuracy_score(yte, m.predict(Xte))
    return accs, (yte == 0).mean()


ACCS, ALWAYS_ALLOW = encoding_accuracy()

# ── The training rows of lab 4 (zero durations clipped to 0.01 s, as the lab does) ──
bps = (raw_df['bytes_sent'] / raw_df['duration'].clip(0.01)).to_frame().values
bps, _ = train_test_split(bps, test_size=0.2, random_state=42)
bps_standard = StandardScaler().fit_transform(bps).flatten()
bps_minmax   = MinMaxScaler().fit_transform(bps).flatten()
bps = bps.flatten()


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


def header(ax, P, x, y, w, h, label, **text):
    """The head cell of a table column."""
    cell(ax, P, x, y, w, h, label, P.soft(P.dim, 0.28), **{"fontweight": "bold", **text})


# ══════════════════════════════════════════════════════════════════════════════
# 1. fe_raw_log_dtypes — sample raw log with column dtype colour coding
# ══════════════════════════════════════════════════════════════════════════════
def viz_raw_log_dtypes(P):
    columns = [('timestamp', 11, 'string', P.bad), ('src_ip', 14.2, 'string', P.bad),
               ('dst_port', 9, 'int', P.info), ('protocol', 9.4, 'string', P.bad),
               ('bytes_sent', 11, 'int', P.info), ('duration_str', 11.4, 'string', P.warn)]
    fig, ax = canvas(36)
    x = 0
    for name, w, kind, colour in columns:
        cell(ax, P, x, 30.6, w - 0.4, 5, f"{name}\n({kind})", colour, fontweight="bold", linespacing=1.3,
             fontsize=10 if name == 'duration_str' else 10.5)
        for r in range(4):
            value = str(raw_df[name].iloc[r])
            if name == 'timestamp':
                value = value[:16].replace(" ", "\n")
            cell(ax, P, x, 26 - r * 4.6, w - 0.4, 4.4, value, family="monospace", fontsize=10)
        x += w
    for i, (colour, text) in enumerate([(P.info, "numeric: sklearn accepts it"),
                                        (P.warn, "string, but easy to parse (strip the 's', cast to float)"),
                                        (P.bad, "string: sklearn rejects it (needs encoding)")]):
        y = 7.4 - i * 3.1
        ax.add_patch(Rectangle((0, y), 2.2, 2.2, facecolor=colour, edgecolor="none"))
        ax.text(3.4, y + 1.05, text, fontsize=11, va="center")
    save(fig, "fe_raw_log_dtypes", P)


# ══════════════════════════════════════════════════════════════════════════════
# 2. fe_sklearn_rejects — flow showing the ValueError on protocol column
# ══════════════════════════════════════════════════════════════════════════════
def viz_sklearn_rejects(P):
    fig, ax = canvas(17)
    box(ax, P, 0, 0, 16, 16.4, "raw_df\n\nbytes_sent\nbytes_received\nprotocol\npackets", P.neutral,
        family="monospace", fontsize=10.5)
    arrow(ax, (16.4, 8.2), (26.4, 8.2), P.dim)
    ax.text(21.2, 9.6, ".fit(X, y)", ha="center", fontsize=10.5, family="monospace")
    box(ax, P, 26.8, 4, 16, 8.4, "Logistic-\nRegression", P.info, fontsize=11.5, fontweight="bold")
    arrow(ax, (43.2, 8.2), (47.8, 8.2), P.bad)
    box(ax, P, 48.2, 0, 17.8, 16.4, "", P.bad)
    ax.text(57.1, 13, "✗ ValueError", ha="center", va="center", fontsize=11.5, fontweight="bold", color=P.bad)
    ax.text(57.1, 6.6, "could not\nconvert string\nto float: 'TCP'", ha="center", va="center", fontsize=10.5,
            linespacing=1.4)
    save(fig, "fe_sklearn_rejects", P)


# ══════════════════════════════════════════════════════════════════════════════
# 3. fe_transformation_plan — raw column → action map
# ══════════════════════════════════════════════════════════════════════════════
def viz_transformation_plan(P):
    plan = [
        ('timestamp',   'extract hour / day / business_hours',  P.warn),
        ('src_ip',      'is_private flag (RFC1918 lookup)',     P.warn),
        ('dst_ip',      'is_private + reputation lookup',       P.warn),
        ('dst_port',    'port_risk_score lookup table',         P.c1),
        ('protocol',    'one-hot encode (TCP / UDP / ICMP)',    P.c1),
        ('bytes_sent',  'use directly (numeric)',               P.info),
        ('bytes_received', 'use directly (numeric)',            P.info),
        ('packets',     'use directly (numeric)',               P.info),
        ('duration_str', 'strip "s", cast to float',            P.warn),
        ('action',      'drop: this is the LABEL, not a feature', P.bad),
    ]
    fig, ax = canvas(48)
    ax.text(8.5, 46.4, "raw column", ha="center", va="center", fontsize=11.5, fontweight="bold")
    ax.text(43, 46.4, "transformation", ha="center", va="center", fontsize=11.5, fontweight="bold")
    for i, (col, action, colour) in enumerate(plan):
        y = 40 - i * 4.4
        box(ax, P, 0, y, 17, 3.9, col, P.line_strong, family="monospace", fontsize=10.5, color=P.text)
        arrow(ax, (17.4, y + 1.95), (22.2, y + 1.95), colour)
        ax.add_patch(Rectangle((22.8, y), 43.2, 3.9, facecolor=P.soft(colour, 0.20), edgecolor="none"))
        ax.add_patch(Rectangle((22.8, y), 1.1, 3.9, facecolor=colour, edgecolor="none"))
        ax.text(25.4, y + 1.9, action, va="center", fontsize=11)
    save(fig, "fe_transformation_plan", P)


# ══════════════════════════════════════════════════════════════════════════════
# 4. fe_derived_features — three formula cards with worked example
# ══════════════════════════════════════════════════════════════════════════════
def viz_derived_features(P):
    row = raw_df.iloc[0]
    bs, br, pkts, dur = int(row['bytes_sent']), int(row['bytes_received']), int(row['packets']), float(row['duration'])
    cards = [
        ("bytes_per_second", "bytes_sent\n/ duration", f"{bs} / {dur:.2f}", f"= {bs / dur:,.0f} B/s",
         "speed of\nthe upload", P.c1),
        ("packet_rate", "packets\n/ duration", f"{pkts} / {dur:.2f}", f"= {pkts / dur:.2f} pkt/s",
         "packets in\none second", P.c2),
        ("bytes_ratio", "bytes_sent /\n(bytes_received + 1)", f"{bs} / ({br} + 1)", f"= {bs / (br + 1):.2f}",
         "above 1: more sent\nthan received", P.c3),
    ]
    fig, ax = canvas(32)
    w = 21.2
    for i, (name, formula, worked, result, meaning, colour) in enumerate(cards):
        x = i * 22.4
        mid = x + w / 2
        ax.add_patch(Rectangle((x, 0), w, 31.6, facecolor=P.soft(colour, 0.10), edgecolor="none"))
        cell(ax, P, x, 27, w, 4.6, name, colour, fontsize=11, fontweight="bold", family="monospace")
        ax.text(mid, 22.7, formula, ha="center", va="center", fontsize=10.5, family="monospace", linespacing=1.4)
        ax.add_patch(Rectangle((x + 1, 10.2), w - 2, 8.2, facecolor=P.card, edgecolor=colour, linewidth=1.3))
        ax.text(mid, 16, worked, ha="center", va="center", fontsize=10.5, family="monospace")
        ax.text(mid, 12.6, result, ha="center", va="center", fontsize=12, family="monospace", fontweight="bold")
        ax.text(mid, 5.2, meaning, ha="center", va="center", fontsize=10.5, linespacing=1.4)
    save(fig, "fe_derived_features", P)


# ══════════════════════════════════════════════════════════════════════════════
# 5. fe_port_risk_table — coloured port → risk lookup
# ══════════════════════════════════════════════════════════════════════════════
def viz_port_risk_table(P):
    # from cyan (standard) over blue, violet and magenta to red (dangerous)
    risk = {1: P.c2, 2: P.s2, 3: P.c1, 4: P.c3, 5: P.bad}
    rows = [
        ("80",   "HTTP",       1, "standard web"),
        ("443",  "HTTPS",      1, "standard encrypted web"),
        ("53",   "DNS",        2, "watch for DNS tunnelling"),
        ("8080", "HTTP (alt)", 2, "proxies and admin panels"),
        ("22",   "SSH",        3, "legitimate but targeted"),
        ("21",   "FTP",        4, "credentials in clear text"),
        ("3389", "RDP",        5, "frequently exploited"),
    ]
    xs, ws = [0, 11, 24, 36], [10.6, 12.6, 11.6, 30]
    fig, ax = canvas(35)
    for x, w, name in zip(xs, ws, ["dst_port", "service", "risk score", "why"]):
        header(ax, P, x, 30.6, w, 4, name, fontsize=11)
    for r, (port, service, score, why) in enumerate(rows):
        y = 26.2 - r * 4.3
        cell(ax, P, xs[0], y, ws[0], 4.1, port, fontsize=11.5, family="monospace")
        cell(ax, P, xs[1], y, ws[1], 4.1, service, fontsize=11)
        cell(ax, P, xs[2], y, ws[2], 4.1, "")
        box(ax, P, xs[2] + 2.8, y + 0.5, 6, 3.1, str(score), risk[score], solid=True, fontsize=12.5, fontweight="bold")
        cell(ax, P, xs[3], y, ws[3], 4.1, "")
        ax.text(xs[3] + 1.3, y + 2, why, va="center", fontsize=11)
    save(fig, "fe_port_risk_table", P)


# ══════════════════════════════════════════════════════════════════════════════
# 6. fe_business_hours — bytes_per_second business vs off-hours bar chart
# ══════════════════════════════════════════════════════════════════════════════
def viz_business_hours(P):
    groups = [raw_df[raw_df['is_business_hours'] == v]['bytes_per_second'] for v in (1, 0)]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 4.0))
    for ax, vals, title in ((axes[0], [len(g) for g in groups], "Number of connections"),
                            (axes[1], [g.mean() for g in groups], "Mean bytes_per_second")):
        ax.bar(["Business\nhours", "Off hours"], vals, width=0.66, color=[P.c1, P.c2])
        ax.set_title(title, fontsize=12)
        for i, v in enumerate(vals):
            ax.text(i, v + max(vals) * 0.015, f"{v:,.0f}", ha="center", va="bottom", fontsize=12, fontweight="bold")
        ax.set_ylim(0, max(vals) * 1.1)
        ax.grid(False)
        ax.tick_params(axis="x", length=0, labelsize=11)
        ax.yaxis.set_major_formatter("{x:,.0f}")
        ax.locator_params(axis="y", nbins=5)
    fig.tight_layout(w_pad=2)
    save(fig, "fe_business_hours", P)


# ══════════════════════════════════════════════════════════════════════════════
# 7. fe_label_vs_onehot — side-by-side encoding comparison
# ══════════════════════════════════════════════════════════════════════════════
def viz_label_vs_onehot(P):
    samples = ["TCP", "UDP", "ICMP", "TCP", "UDP"]
    label_map = {"ICMP": 0, "TCP": 1, "UDP": 2}
    names = ["ICMP", "TCP", "UDP"]
    fig, ax = canvas(36)
    ax.text(10.9, 34, "✗ LabelEncoder", ha="center", va="center", fontsize=12.5, fontweight="bold", color=P.bad)
    ax.text(45.4, 34, "✓ OneHotEncoder", ha="center", va="center", fontsize=12.5, fontweight="bold", color=P.good)
    header(ax, P, 0, 27.2, 9.3, 4.6, "protocol")
    header(ax, P, 9.5, 27.2, 12.4, 4.6, "protocol_\nlabel", linespacing=1.15)
    header(ax, P, 25, 27.2, 9.3, 4.6, "protocol")
    for j, name in enumerate(names):
        header(ax, P, 34.5 + j * 10.5, 27.2, 10.3, 4.6, f"proto_\n{name}", linespacing=1.15)
    for i, s in enumerate(samples):
        y = 22.8 - i * 4.2
        mono = dict(family="monospace", fontsize=11.5)
        cell(ax, P, 0, y, 9.3, 4, s, **mono)
        cell(ax, P, 9.5, y, 12.4, 4, str(label_map[s]), color=P.bad, fontweight="bold", **mono)
        cell(ax, P, 25, y, 9.3, 4, s, **mono)
        for j, name in enumerate(names):
            hit = name == s
            cell(ax, P, 34.5 + j * 10.5, y, 10.3, 4, str(int(hit)), P.soft(P.good, 0.30) if hit else None,
                 color=P.text if hit else P.dim, fontweight="bold" if hit else "normal", **mono)
    ax.text(10.9, 2.3, "The model reads: TCP is\nhalfway from ICMP to UDP", ha="center", va="center",
            fontsize=10.5, linespacing=1.4)
    ax.text(45.4, 2.3, "Each protocol has its own flag:\nno order, no distance", ha="center", va="center",
            fontsize=10.5, linespacing=1.4)
    save(fig, "fe_label_vs_onehot", P)


# ══════════════════════════════════════════════════════════════════════════════
# 8. fe_dummy_trap — drop=first explained
# ══════════════════════════════════════════════════════════════════════════════
def viz_dummy_trap(P):
    fig, ax = canvas(28)
    ax.text(20.5, 26, "All 3 columns", ha="center", va="center", fontsize=12, fontweight="bold")
    ax.text(56, 26, "drop='first': 2 columns", ha="center", va="center", fontsize=11, fontweight="bold", color=P.good)
    names = ["ICMP", "TCP", "UDP"]
    for j, name in enumerate(names):
        header(ax, P, 6.4 + j * 9.6, 19.6, 9.4, 4.4, f"proto_\n{name}", linespacing=1.1, fontsize=10)
        if j:
            header(ax, P, 46.4 + (j - 1) * 9.8, 19.6, 9.6, 4.4, f"proto_\n{name}", linespacing=1.1, fontsize=10)
    for r, row in enumerate(["TCP", "UDP", "ICMP"]):
        y = 15 - r * 4.4
        ax.text(5.6, y + 2, row, ha="right", va="center", fontsize=11, fontweight="bold")
        for j, name in enumerate(names):
            hit = name == row
            redundant = hit and row == "ICMP"
            face = P.soft(P.bad if redundant else P.good, 0.30) if hit else None
            mono = dict(family="monospace", fontsize=11.5, fontweight="bold" if hit else "normal",
                        color=P.text if hit else P.dim)
            cell(ax, P, 6.4 + j * 9.6, y, 9.4, 4.2, str(int(hit)), face, **mono)
            if j:
                cell(ax, P, 46.4 + (j - 1) * 9.8, y, 9.6, 4.2, str(int(hit)), face, **mono)
    arrow(ax, (36.2, 13), (45.2, 13), P.good)
    ax.text(40.6, 16.4, "drop\nreference", ha="center", va="center", fontsize=10.5, fontweight="bold",
            color=P.good, linespacing=1.25)
    ax.text(33, 2, "proto_TCP = 0 and proto_UDP = 0 can only mean ICMP: the red 1 is redundant.",
            ha="center", va="center", fontsize=10.5)
    save(fig, "fe_dummy_trap", P)


# ══════════════════════════════════════════════════════════════════════════════
# 9. fe_encoding_accuracy — TASK 4 model comparison bar chart
# ══════════════════════════════════════════════════════════════════════════════
def viz_encoding_accuracy(P):
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    for x, (name, colour) in enumerate((('LabelEncoded', P.bad), ('OneHotEncoded', P.good))):
        ax.bar([x], [ACCS[name]], width=0.62, color=colour)
        ax.text(x, ACCS[name] + 0.015, f"{ACCS[name]:.3f}", ha="center", va="bottom", fontsize=13, fontweight="bold")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["✗ LabelEncoded", "✓ OneHotEncoded"], fontsize=11.5, color=P.text)
    ax.tick_params(axis="x", length=0)
    ax.grid(False)
    ax.set_ylim(0, 1.0); ax.set_xlim(-0.5, 1.95)
    ax.set_ylabel("test-set accuracy")
    ax.axhline(ALWAYS_ALLOW, color=P.text, linestyle="--", linewidth=1.5)
    ax.text(1.94, ALWAYS_ALLOW - 0.02, f"always ALLOW\n= {ALWAYS_ALLOW:.3f}", ha="right", va="top", fontsize=11)
    diff = ACCS['OneHotEncoded'] - ACCS['LabelEncoded']
    ax.text(1.94, 0.93, f"one-hot: {diff:+.3f}", ha="right", va="center", fontsize=12, fontweight="bold",
            color=P.good if diff > 0 else P.bad)
    save(fig, "fe_encoding_accuracy", P)


# ══════════════════════════════════════════════════════════════════════════════
# 10. fe_scaler_compare — StandardScaler vs MinMaxScaler with outlier
# ══════════════════════════════════════════════════════════════════════════════
def viz_scaler_compare(P):
    fig, axes = plt.subplots(3, 1, figsize=(6.6, 6.6))
    panels = [
        (bps, P.soft(P.dim, 0.75), "Raw bytes_per_second", "bytes per second",
         f"median {np.median(bps):,.0f}\nmax {bps.max():,.0f}\n(long tail)"),
        (bps_standard, P.c1, "StandardScaler: (x − μ) / σ", "z-score",
         f"median {np.median(bps_standard):+.2f}\nrange {bps_standard.min():.1f} to {bps_standard.max():.1f}"),
        (bps_minmax, P.c2, "MinMaxScaler: (x − min) / (max − min)", "scaled to 0 … 1",
         f"median {np.median(bps_minmax):.3f}\nrange {bps_minmax.min():.2f} to {bps_minmax.max():.2f}"),
    ]
    for ax, (values, colour, title, label, note) in zip(axes, panels):
        ax.hist(values, bins=30, color=colour, edgecolor=P.card, linewidth=0.6)
        ax.set_title(title, loc="left", fontsize=12, pad=6)
        ax.set_xlabel(label)
        ax.set_ylabel("rows")
        ax.grid(False)
        ax.text(0.99, 0.92, note, transform=ax.transAxes, ha="right", va="top", fontsize=11.5, linespacing=1.4)
    axes[0].xaxis.set_major_formatter("{x:,.0f}")
    axes[1].axvline(0, linestyle="--", color=P.text, linewidth=1.3)
    fig.tight_layout(h_pad=1)
    save(fig, "fe_scaler_compare", P)


# ══════════════════════════════════════════════════════════════════════════════
# 11. fe_scaler_leakage — fit-on-train vs fit-on-all
# ══════════════════════════════════════════════════════════════════════════════
def viz_scaler_leakage(P):
    fig, ax = canvas(48)

    def flow(y, title, colour, scaler, note, train_text, test_text):
        ax.text(0, y + 20.6, title, va="center", fontsize=12, fontweight="bold", color=colour)
        for dy, name, c, text in ((10.4, "train", P.c1, train_text), (3.2, "test", P.c2, test_text)):
            box(ax, P, 0, y + dy, 13, 5.6, f"X_{name}", c, family="monospace", fontsize=11.5)
            box(ax, P, 53, y + dy, 13, 5.6, f"scaled {name}", c, fontsize=11.5)
            middle = 9.6 + (3 if name == "train" else -3)
            leak = colour == P.bad and name == "test"
            style = "--" if text.startswith("transform") else "-"
            arrow(ax, (13.4, y + dy + 2.8), (24.6, y + middle), P.bad if leak else c, style)
            arrow(ax, (41.4, y + middle), (52.6, y + dy + 2.8), P.bad if leak else c, style)
            ax.text(18.6, y + (15.3 if name == "train" else 3.6), text, ha="center", va="center",
                    fontsize=10.5, fontweight="bold" if leak else "normal", color=P.bad if leak else P.text)
        box(ax, P, 25, y + 4.6, 16, 10, scaler, colour, fontsize=11)
        ax.text(33, y + 0.6, note, ha="center", va="center", fontsize=10.5)

    flow(25.5, "✓ Correct: fit on TRAIN, transform BOTH", P.good, "scaler\nlearns μ, σ\nfrom train only",
         "The test statistics stay hidden until prediction time.", "fit", "transform")
    flow(0.4, "✗ Wrong: fit on EVERYTHING (data leakage)", P.bad, "scaler\nlearns μ, σ from\ntrain + test",
         "The test set leaks its mean and std into the scaler: optimistic scores.", "fit", "fit")
    ax.plot([0, 66], [23.6, 23.6], color=P.line_strong, lw=1)
    save(fig, "fe_scaler_leakage", P)


# ══════════════════════════════════════════════════════════════════════════════
# 12. fe_pipeline_flow — sklearn Pipeline diagram
# ══════════════════════════════════════════════════════════════════════════════
def viz_pipeline_flow(P):
    fig, ax = canvas(20)
    ax.text(33, 18, "Pipeline([('scaler', StandardScaler()),\n          ('model', LogisticRegression())])",
            ha="center", va="center", fontsize=11, family="monospace", linespacing=1.4)
    steps = [(0, 13, "raw\nX_train", P.neutral, False), (16.6, 15.6, "scaler\n.fit_transform", P.c2, False),
             (35.8, 13, "model\n.fit", P.c1, False), (52.4, 13.6, "trained\npipeline", P.text, True)]
    for x, w, label, colour, solid in steps:
        box(ax, P, x, 5, w, 8, label, colour, solid=solid, fontsize=11.5, fontweight="bold" if solid else "normal")
        if x:
            arrow(ax, (x - 3.4, 9), (x - 0.3, 9), P.dim)
    ax.text(33, 1.4, ".fit() learns the scaler from train; .predict() only transforms new data.",
            ha="center", va="center", fontsize=10.5)
    save(fig, "fe_pipeline_flow", P)


# ── Run everything ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    pictures = [viz_raw_log_dtypes, viz_sklearn_rejects, viz_transformation_plan,
                viz_derived_features, viz_port_risk_table, viz_business_hours,
                viz_label_vs_onehot, viz_dummy_trap, viz_encoding_accuracy,
                viz_scaler_compare, viz_scaler_leakage, viz_pipeline_flow]
    for P in each_look():
        for picture in pictures:
            picture(P)
        print(f"  {len(pictures)} feature engineering pictures written for the {P.look} look")
    print(ACCS, round(ALWAYS_ALLOW, 3))
