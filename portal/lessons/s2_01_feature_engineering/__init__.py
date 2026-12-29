"""
Lesson 2.1 — Feature Engineering
Flask Blueprint for the interactive firewall-log feature engineering explorer.
"""

import numpy as np
import pandas as pd
from flask import Blueprint, render_template, jsonify, request
from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

bp = Blueprint(
    "s2_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s2_01"
LESSON_TITLE = "Feature Engineering"

# ── Generate synthetic firewall log at import time ─────────────────────────

# The same 2,000 connections as in the four labs of this lesson.
np.random.seed(42)
N = 2000
timestamps = pd.date_range('2024-01-15 08:00', periods=N, freq='45min')
off_hours = (timestamps.hour < 9) | (timestamps.hour > 17) | (timestamps.dayofweek > 4)
# Some connections are hostile, and a larger share of them arrive off hours
hostile = np.random.rand(N) < np.where(off_hours, 0.35, 0.15)

def pick(values, p_normal, p_hostile):
    return np.where(hostile, np.random.choice(values, N, p=p_hostile),
                             np.random.choice(values, N, p=p_normal))

protocols = pick(['TCP', 'UDP', 'ICMP'], [0.88, 0.08, 0.04], [0.25, 0.40, 0.35])
dst_ports = pick([80, 443, 22, 3389, 8080, 53], [0.30, 0.40, 0.05, 0.03, 0.10, 0.12],
                                                [0.10, 0.15, 0.25, 0.25, 0.10, 0.15])
durations = np.random.exponential(2, N).round(2)
# Hostile traffic moves faster and sends more than it receives
bytes_sent = (60 + durations * np.random.lognormal(np.where(hostile, 8.7, 8.0), 0.8)).astype(int)
bytes_received = (bytes_sent * np.random.lognormal(np.where(hostile, -0.4, 0.4), 0.8)).astype(int)
packets = 1 + np.random.poisson(durations * np.random.lognormal(np.where(hostile, 2.8, 2.0), 0.6))
# The firewall blocks hostile traffic and gets 5% of its decisions wrong
actions = np.where(hostile ^ (np.random.rand(N) < 0.05), 'BLOCK', 'ALLOW')

src_ips = [f"192.168.{np.random.randint(0,5)}.{np.random.randint(1,254)}"
              if np.random.rand() < 0.7 else
              f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,254)}"
              for _ in range(N)]
dst_ips = [f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.0.{np.random.randint(1,254)}"
              for _ in range(N)]

raw_df = pd.DataFrame({
    'timestamp': timestamps.astype(str),
    'src_ip': src_ips,
    'dst_ip': dst_ips,
    'src_port': np.random.randint(1024, 65535, N),
    'dst_port': dst_ports,
    'protocol': protocols,
    'bytes_sent': bytes_sent,
    'bytes_received': bytes_received,
    'packets': packets,
    'duration_str': [f"{d}s" for d in durations],
    'action': actions
})

# ── Derive all features ───────────────────────────────────────────────────

# Durations below 0.01 s are set to 0.01, as in lab 4, so that no rate divides by zero.
raw_df['duration'] = raw_df['duration_str'].str.rstrip('s').astype(float).clip(0.01)
raw_df['bytes_per_second'] = np.where(
    raw_df['duration'] > 0, raw_df['bytes_sent'] / raw_df['duration'], 0
)
raw_df['packet_rate'] = np.where(
    raw_df['duration'] > 0, raw_df['packets'] / raw_df['duration'], 0
)
raw_df['bytes_ratio'] = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)
raw_df['hour_of_day'] = timestamps.hour
raw_df['is_business_hours'] = (
    (raw_df['hour_of_day'] >= 9) & (raw_df['hour_of_day'] <= 17) &
    (timestamps.dayofweek < 5)    # Monday to Friday
).astype(int)

PORT_RISK_MAP = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}
raw_df['port_risk_score'] = raw_df['dst_port'].apply(
    lambda p: PORT_RISK_MAP.get(p, 3 if p < 1024 else 1)
)

# Label: 1 = the firewall blocked the connection
raw_df['label'] = (raw_df['action'] == 'BLOCK').astype(int)

# ── Pre-compute encodings ─────────────────────────────────────────────────

le = LabelEncoder()
raw_df['protocol_label'] = le.fit_transform(raw_df['protocol'])
label_mapping = {cls: int(idx) for idx, cls in enumerate(le.classes_)}

ohe = OneHotEncoder(sparse_output=False, drop='first')
ohe_matrix = ohe.fit_transform(raw_df[['protocol']])
ohe_names = list(ohe.get_feature_names_out(['protocol']))
ohe_dropped = str(ohe.categories_[0][0])

proto_dummies = pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True)

# ── Pre-compute scaling comparison ────────────────────────────────────────

bps_values = raw_df['bytes_per_second'].values.reshape(-1, 1)
ss = StandardScaler()
bps_standard = ss.fit_transform(bps_values).flatten()
mm = MinMaxScaler()
bps_minmax = mm.fit_transform(bps_values).flatten()

# Histogram bins for scaling comparison
def histogram_data(values, n_bins=20):
    counts, edges = np.histogram(values, bins=n_bins)
    return {
        "counts": counts.tolist(),
        "edges": [round(float(e), 3) for e in edges],
    }

scaling_comparison = {
    "original": histogram_data(raw_df['bytes_per_second'].values),
    "standard": histogram_data(bps_standard),
    "minmax": histogram_data(bps_minmax),
    "stats": {
        "original": {
            "mean": round(float(raw_df['bytes_per_second'].mean()), 1),
            "std": round(float(raw_df['bytes_per_second'].std()), 1),
            "min": round(float(raw_df['bytes_per_second'].min()), 1),
            "max": round(float(raw_df['bytes_per_second'].max()), 1),
        },
        "standard": {
            "mean": round(float(bps_standard.mean()), 3),
            "std": round(float(bps_standard.std()), 3),
            "min": round(float(bps_standard.min()), 2),
            "max": round(float(bps_standard.max()), 2),
        },
        "minmax": {
            "mean": round(float(bps_minmax.mean()), 3),
            "std": round(float(bps_minmax.std()), 3),
            "min": round(float(bps_minmax.min()), 2),
            "max": round(float(bps_minmax.max()), 2),
        },
    }
}

# ── Pre-compute feature impact (train with different feature subsets) ─────

ALL_FEATURES = [
    'bytes_sent', 'bytes_received', 'packets', 'duration',
    'bytes_per_second', 'packet_rate', 'bytes_ratio',
    'port_risk_score', 'hour_of_day', 'is_business_hours',
]

# Lab 4: the raw number columns against the engineered features (which add the protocol columns)
LAB_RAW = ['bytes_sent', 'bytes_received', 'packets', 'duration', 'dst_port']
LAB_ENGINEERED = ['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']

feature_impact_cache = {}


def train_with_features(feature_list, protocol=True):
    key = (protocol, *sorted(feature_list))
    if key in feature_impact_cache:
        return feature_impact_cache[key]

    X = raw_df[list(feature_list)].copy()
    if protocol:
        X = pd.concat([X, proto_dummies], axis=1)
    y = raw_df['label']

    if y.sum() < 2:
        return {"acc": 0, "prec": 0, "rec": 0, "f1": 0}

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_tr)
    X_te_s = scaler.transform(X_te)

    model = LogisticRegression(max_iter=1000)
    model.fit(X_tr_s, y_tr)
    y_pred = model.predict(X_te_s)

    result = {
        "acc": round(float(accuracy_score(y_te, y_pred)), 3),
        "prec": round(float(precision_score(y_te, y_pred, zero_division=0)), 3),
        "rec": round(float(recall_score(y_te, y_pred, zero_division=0)), 3),
        "f1": round(float(f1_score(y_te, y_pred, zero_division=0)), 3),
    }
    feature_impact_cache[key] = result
    return result


# Pre-warm: train with all features and with subsets
for combo in [
    ALL_FEATURES,
    ['bytes_sent', 'bytes_received', 'packets', 'duration'],
    ['bytes_sent', 'bytes_received', 'packets', 'duration', 'bytes_per_second'],
    ['bytes_sent', 'bytes_received', 'packets', 'duration', 'bytes_per_second', 'port_risk_score'],
    LAB_ENGINEERED,
]:
    train_with_features(combo)

# ── Column metadata for templates ─────────────────────────────────────────

COLUMN_META = [
    {"name": "timestamp",    "dtype": "string",  "example": "2024-01-15 08:00:00", "usable": False,
     "transform": "Extract: hour_of_day, is_business_hours"},
    {"name": "src_ip",       "dtype": "string",  "example": "192.168.1.191",       "usable": False,
     "transform": "Extract: is_private, subnet"},
    {"name": "dst_ip",       "dtype": "string",  "example": "138.230.0.50",        "usable": False,
     "transform": "Extract: is_private, known-bad lookup"},
    {"name": "src_port",     "dtype": "int",     "example": "53815",               "usable": True,
     "transform": "Use directly (or drop — ephemeral)"},
    {"name": "dst_port",     "dtype": "int",     "example": "22",                  "usable": True,
     "transform": "Map to port_risk_score"},
    {"name": "protocol",     "dtype": "string",  "example": "TCP",                 "usable": False,
     "transform": "One-hot encode (TCP/UDP/ICMP)"},
    {"name": "bytes_sent",   "dtype": "int",     "example": "1758",                "usable": True,
     "transform": "Use directly"},
    {"name": "bytes_received", "dtype": "int",   "example": "615",                 "usable": True,
     "transform": "Use directly"},
    {"name": "packets",      "dtype": "int",     "example": "7",                   "usable": True,
     "transform": "Use directly"},
    {"name": "duration_str", "dtype": "string",  "example": "0.94s",               "usable": False,
     "transform": "Strip 's' suffix → float"},
    {"name": "action",       "dtype": "string",  "example": "ALLOW",               "usable": False,
     "transform": "Drop — this is the label"},
]

# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "The Raw Log",           "sub": "What a firewall export looks like",       "icon": "raw-log"},
    {"id": 1, "title": "Transformation Plan",    "sub": "Which columns need work?",                "icon": "transform-plan"},
    {"id": 2, "title": "Parse Hidden Numbers",   "sub": "Strings that are actually numbers",       "icon": "string-to-number"},
    {"id": 3, "title": "Security Knowledge",     "sub": "Port risk scores from domain expertise",  "icon": "port-shield"},
    {"id": 4, "title": "Encode Categories",      "sub": "Label vs OneHot encoding",                "icon": "category-encode"},
    {"id": 5, "title": "The Scaling Problem",    "sub": "StandardScaler vs MinMaxScaler",          "icon": "scaling-axis"},
    {"id": 6, "title": "Feature Impact",         "sub": "Which features help the model?",          "icon": "bar-ranked"},
    {"id": 7, "title": "The Full Pipeline",      "sub": "Raw log → ML-ready features",             "icon": "pipeline-flow"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A SOC analyst says <em>'just dump the firewall logs into the model.'</em> Why is this a bad idea?",
        "options": [
            "Models work fine with raw logs &mdash; the analyst is right",
            "Models can't read IP addresses, protocol names, timestamps, or duration strings &mdash; you must engineer numeric features that encode security knowledge",
            "Logs are too small for ML",
            "It would violate compliance",
        ],
        "answer": 1,
        "explanation": "Models only understand numbers. Strings like <code>'TCP'</code>, <code>'0.94s'</code>, or <code>'192.168.1.5'</code> need to be parsed, encoded, or transformed into numeric features. <strong>Feature engineering is where the real intelligence lives</strong> &mdash; it's how you teach the model what 'suspicious' looks like.",
    },
    {
        "q": "In a firewall log dataset where you're predicting <code>action = ALLOW/BLOCK</code>, which column should you <strong>never</strong> use as a feature?",
        "options": [
            "bytes_sent",
            "dst_port",
            "action (the label itself)",
            "duration",
        ],
        "answer": 2,
        "explanation": "Using the label as a feature is called <strong>data leakage</strong> &mdash; the model gets the answer as input and gets 100% accuracy in training, then fails completely in production where the label is unknown. Always remove the target column from your feature set.",
    },
    {
        "q": "Two connections both transferred 50,000 bytes. Connection A took 0.5 seconds, Connection B took 50 seconds. The raw <code>bytes_sent</code> is identical &mdash; what feature would expose the suspicious one?",
        "options": [
            "bytes_received",
            "bytes_per_second (a derived feature)",
            "dst_ip",
            "protocol",
        ],
        "answer": 1,
        "explanation": "Connection A is moving 100,000 B/s &mdash; possibly <strong>data exfiltration</strong>. Connection B is just 1,000 B/s &mdash; normal browsing. The raw byte count can't tell them apart, but the <em>derived feature</em> <code>bytes_per_second</code> immediately exposes the difference. This is why feature engineering matters.",
    },
    {
        "q": "You label-encode protocols as <code>ICMP=0, TCP=1, UDP=2</code>. What hidden problem does this create for a linear model?",
        "options": [
            "Nothing &mdash; it's a clean encoding",
            "It implies UDP is 'twice' TCP and TCP sits 'between' ICMP and UDP &mdash; a meaningless ordering for nominal categories",
            "It uses too much memory",
            "It only works for two classes",
        ],
        "answer": 1,
        "explanation": "A linear model multiplies features by weights, so it interprets <code>2</code> (UDP) as twice <code>1</code> (TCP). For nominal categories there is <strong>no real ordering</strong>. Use <strong>one-hot encoding</strong> instead, which gives each category its own independent column. In lab 3 that lifts logistic regression from 0.755 to 0.807.",
    },
    {
        "q": "Your dataset has one extreme outlier: a single connection with bytes_per_second = 10,000,000 while everything else is under 5,000. What happens if you scale with <code>MinMaxScaler</code>?",
        "options": [
            "MinMax handles outliers gracefully",
            "The outlier becomes 1.0 and all normal traffic gets compressed into 0.000&ndash;0.0005 &mdash; the model can barely distinguish normal points",
            "MinMax will throw an error",
            "The outlier is automatically removed",
        ],
        "answer": 1,
        "explanation": "MinMax maps min&rarr;0 and max&rarr;1 linearly. One huge outlier crushes the entire normal range to near-zero. <strong>StandardScaler</strong> (z-scores) squeezes the normal rows as well, because the outlier inflates the mean and the standard deviation, but it has no upper limit, so the outlier stays clearly visible. When outliers dominate, use <code>RobustScaler</code> or a log transform.",
    },
]


CHALLENGES = {
    0: {
        "q": "Look at the 'duration_str' column. What would happen if you divided bytes_sent by '0.94s'?",
        "a": "You'd get a <strong>TypeError</strong> — Python can't divide a number by a string. The 's' suffix makes it a string, not a float. This is why <strong>parsing</strong> is the first step: strip the suffix, convert to float, then you can compute bytes_per_second.",
    },
    1: {
        "q": "Which column should you NEVER use as a feature? Why?",
        "a": "The <strong>action</strong> column (ALLOW/BLOCK). That's the label — what you're trying to predict. Using it as a feature is called <strong>data leakage</strong>: the model gets the answer as input. In production, you wouldn't know the action before the model decides.",
    },
    2: {
        "q": "A connection sends 50,000 bytes in 0.5 seconds. Another sends 50,000 bytes in 50 seconds. Same bytes_sent — but which is suspicious?",
        "a": "The first one: 100,000 bytes/sec is a rapid data transfer, possibly <strong>exfiltration</strong>. The second is 1,000 bytes/sec — normal browsing. Raw bytes_sent can't distinguish them, but <strong>bytes_per_second</strong> immediately flags the anomaly.",
    },
    3: {
        "q": "Why is port 3389 (RDP) scored as risk 5, while port 443 (HTTPS) is risk 1?",
        "a": "RDP provides <strong>full remote desktop access</strong> — attackers who reach it can control the machine. HTTPS is standard encrypted web traffic. The risk score embeds <strong>domain expertise</strong> that the model doesn't need to learn from data.",
    },
    4: {
        "q": "If you label-encode protocols as ICMP=0, TCP=1, UDP=2 — what false relationship does a linear model learn?",
        "a": "It learns that TCP is 'between' ICMP and UDP, and that UDP is 'twice as much as' TCP. A linear model multiplies the feature by a weight — so <code>weight × 2</code> (UDP) is always double <code>weight × 1</code> (TCP). This is <strong>meaningless</strong> for nominal categories.",
    },
    5: {
        "q": "You have one connection that transferred 100,000 bytes/sec while all others are under 5,000. What happens with MinMaxScaler?",
        "a": "MinMaxScaler maps min→0 and max→1. That one outlier becomes 1.0, and all normal traffic gets compressed into 0.00–0.05. The model can barely distinguish normal connections. <strong>StandardScaler</strong> squeezes the normal rows too, because the outlier inflates the mean and the standard deviation, but the outlier keeps a high z-score and stays visible. When outliers dominate, use RobustScaler or a log transform.",
    },
    6: {
        "q": "Remove all engineered features and train with just raw columns. Then add bytes_per_second. What happens?",
        "a": "The four raw columns (plus the protocol columns) give an accuracy of 0.820. Adding <strong>bytes_per_second</strong> helps a little: 0.828, and recall goes from 0.683 to 0.699. It captures transfer speed — a <strong>derived signal</strong> that neither bytes_sent nor duration alone express. Turn on all features and accuracy reaches 0.885: several derived features together make the difference.",
    },
    7: {
        "q": "A SOC analyst says 'just dump the logs into the model.' What would you tell them?",
        "a": "Models can't read IP addresses, protocol names, or timestamps. You need to <strong>engineer features</strong> that encode security knowledge: bytes_per_second for exfil speed, port_risk for attack surface, is_business_hours for anomaly timing. The transformation is where the real intelligence lives.",
    },
}


# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage2_intermediate/01_feature_engineering"

MATERIALS = {
    0: [("lecture", "Why Raw Logs Fail", f"{_base}/1_why_raw_logs_fail/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_why_raw_logs_fail/handson.md"),
        ("solution", "Solution", f"{_base}/1_why_raw_logs_fail/solution_why_raw_logs_fail.py")],
    1: [("lecture", "Why Raw Logs Fail", f"{_base}/1_why_raw_logs_fail/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_why_raw_logs_fail/handson.md"),
        ("solution", "Solution", f"{_base}/1_why_raw_logs_fail/solution_why_raw_logs_fail.py")],
    2: [("lecture", "Numeric Feature Extraction", f"{_base}/2_numeric_feature_extraction/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_numeric_feature_extraction/handson.md"),
        ("solution", "Solution", f"{_base}/2_numeric_feature_extraction/solution_numeric_feature_extraction.py")],
    3: [("lecture", "Numeric Feature Extraction", f"{_base}/2_numeric_feature_extraction/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_numeric_feature_extraction/handson.md"),
        ("solution", "Solution", f"{_base}/2_numeric_feature_extraction/solution_numeric_feature_extraction.py")],
    4: [("lecture", "Categorical Encoding", f"{_base}/3_categorical_encoding/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_categorical_encoding/handson.md"),
        ("solution", "Solution", f"{_base}/3_categorical_encoding/solution_categorical_encoding.py")],
    5: [("lecture", "Scaling & Validation", f"{_base}/4_scaling_and_validation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_scaling_and_validation/handson.md"),
        ("solution", "Solution", f"{_base}/4_scaling_and_validation/solution_scaling_and_validation.py")],
    6: [("lecture", "Scaling & Validation", f"{_base}/4_scaling_and_validation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_scaling_and_validation/handson.md"),
        ("solution", "Solution", f"{_base}/4_scaling_and_validation/solution_scaling_and_validation.py")],
    7: [("lecture", "Feature Engineering Overview", f"{_base}/README.md")],
}


# ── Helper to build template context ──────────────────────────────────────

def base_ctx(step_num):
    return {
        "steps": STEPS,
        "current": step_num,
        "challenge": CHALLENGES[step_num],
        "lesson_id": LESSON_ID,
        "lesson_title": LESSON_TITLE,
        "url_prefix": f"/lesson/{LESSON_ID}",
        "materials": MATERIALS.get(step_num, []),
        "quiz_count": len(QUIZ),
        "is_quiz": False,
    }


# ── Routes ────────────────────────────────────────────────────────────────

@bp.route("/quiz")
def quiz():
    return render_template(
        "quiz.html",
        steps=STEPS,
        current=len(STEPS) - 1,
        lesson_id=LESSON_ID,
        lesson_title=LESSON_TITLE,
        url_prefix=f"/lesson/{LESSON_ID}",
        quiz=QUIZ,
        quiz_count=len(QUIZ),
        is_quiz=True,
    )


@bp.route("/")
def index():
    return render_template("s2_01/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404

    ctx = base_ctx(n)

    if n == 0:
        # Raw log preview (first 10 rows)
        preview_cols = ['timestamp', 'src_ip', 'dst_ip', 'src_port', 'dst_port',
                        'protocol', 'bytes_sent', 'bytes_received', 'packets',
                        'duration_str', 'action']
        rows = []
        for _, r in raw_df[preview_cols].head(10).iterrows():
            rows.append({c: str(r[c]) for c in preview_cols})
        ctx["log_rows"] = rows
        ctx["columns"] = preview_cols
        ctx["column_meta"] = COLUMN_META

    elif n == 1:
        ctx["column_meta"] = COLUMN_META
        numeric_count = sum(1 for c in COLUMN_META if c["usable"])
        string_count = sum(1 for c in COLUMN_META if not c["usable"])
        ctx["numeric_count"] = numeric_count
        ctx["string_count"] = string_count

    elif n == 2:
        # Show duration parsing and bytes_per_second derivation
        samples = []
        for _, r in raw_df.head(20).iterrows():
            samples.append({
                "duration_str": r["duration_str"],
                "duration": round(float(r["duration"]), 2),
                "bytes_sent": int(r["bytes_sent"]),
                "bytes_per_second": round(float(r["bytes_per_second"]), 1),
                "packets": int(r["packets"]),
                "packet_rate": round(float(r["packet_rate"]), 2),
                "bytes_received": int(r["bytes_received"]),
                "bytes_ratio": round(float(r["bytes_ratio"]), 3),
            })
        ctx["samples"] = samples
        # Top 5 by bytes_per_second (suspicious)
        top_bps = raw_df.nlargest(5, 'bytes_per_second')
        ctx["top_bps"] = [
            {"idx": int(i), "bps": round(float(r["bytes_per_second"]), 1),
             "bytes_sent": int(r["bytes_sent"]), "duration": round(float(r["duration"]), 2)}
            for i, r in top_bps.iterrows()
        ]

    elif n == 3:
        # Port risk scores
        port_dist = raw_df['dst_port'].value_counts().sort_index()
        ctx["port_risk_map"] = PORT_RISK_MAP
        ctx["port_dist"] = {int(k): int(v) for k, v in port_dist.items()}
        risk_dist = raw_df['port_risk_score'].value_counts().sort_index()
        ctx["risk_dist"] = {int(k): int(v) for k, v in risk_dist.items()}
        risk_labels = {1: 'Standard (HTTP/HTTPS)', 2: 'Watch (DNS, 8080)',
                       3: 'Targeted (SSH)', 4: 'Dangerous (FTP)', 5: 'Critical (RDP)'}
        ctx["risk_labels"] = risk_labels

    elif n == 4:
        # Encoding comparison
        ctx["label_mapping"] = label_mapping
        ctx["ohe_names"] = ohe_names
        ctx["ohe_dropped"] = ohe_dropped
        # 8 rows for display: the first six, plus the first row of any protocol they miss
        first_rows = raw_df['protocol'].drop_duplicates().index
        enc_rows = []
        for i in sorted(set(range(6)) | set(first_rows)):
            enc_rows.append({
                "protocol": raw_df.iloc[i]["protocol"],
                "label_val": int(raw_df.iloc[i]["protocol_label"]),
                "ohe_vals": [int(v) for v in ohe_matrix[i]],
            })
        ctx["enc_rows"] = enc_rows

    elif n == 5:
        ctx["scaling"] = scaling_comparison

    elif n == 6:
        ctx["all_features"] = ALL_FEATURES
        # Pre-compute some combos for instant display
        combos = {
            "raw_only": train_with_features(['bytes_sent', 'bytes_received', 'packets', 'duration']),
            "plus_bps": train_with_features(['bytes_sent', 'bytes_received', 'packets', 'duration', 'bytes_per_second']),
            "plus_risk": train_with_features(['bytes_sent', 'bytes_received', 'packets', 'duration', 'bytes_per_second', 'port_risk_score']),
            "derived_only": train_with_features(LAB_ENGINEERED),
            "all": train_with_features(ALL_FEATURES),
        }
        ctx["precomputed"] = combos

    elif n == 7:
        ctx["n_raw_cols"] = len(COLUMN_META)
        ctx["n_string_cols"] = sum(1 for c in COLUMN_META if not c["usable"])
        ctx["n_final_features"] = len(LAB_ENGINEERED) + len(ohe_names)
        ctx["n_raw_features"] = len(LAB_RAW)
        ctx["final_metrics"] = train_with_features(LAB_ENGINEERED)
        ctx["raw_metrics"] = train_with_features(LAB_RAW, protocol=False)

    return render_template(f"s2_01/step_{n:02d}.html", **ctx)


# ── API endpoints ─────────────────────────────────────────────────────────

@bp.route("/api/train", methods=["POST"])
def api_train():
    """Train a model with the specified features and return metrics."""
    data = request.get_json(force=True)
    features = data.get("features", [])
    # Validate
    valid = [f for f in features if f in ALL_FEATURES]
    if not valid:
        return jsonify({"error": "No valid features selected"}), 400
    result = train_with_features(valid)
    result["features_used"] = valid
    result["n_features"] = len(valid) + len(ohe_names)  # +OHE columns
    return jsonify(result)


@bp.route("/api/scale-with-outlier")
def api_scale_with_outlier():
    """Scale bytes_per_second with an injected outlier of given magnitude."""
    mult = float(request.args.get("mult", 1))
    values = raw_df['bytes_per_second'].values.copy()
    # Inject outlier: replace the max with max * mult
    if mult > 1:
        values[np.argmax(values)] = values.max() * mult

    vals = values.reshape(-1, 1)
    ss_local = StandardScaler()
    mm_local = MinMaxScaler()
    standard = ss_local.fit_transform(vals).flatten()
    minmax = mm_local.fit_transform(vals).flatten()

    return jsonify({
        "standard": histogram_data(standard),
        "minmax": histogram_data(minmax),
        "stats": {
            "standard": {
                "mean": round(float(standard.mean()), 3),
                "median": round(float(np.median(standard)), 3),
                "min": round(float(standard.min()), 2),
                "max": round(float(standard.max()), 2),
            },
            "minmax": {
                "mean": round(float(minmax.mean()), 3),
                "median": round(float(np.median(minmax)), 3),
                "min": round(float(minmax.min()), 2),
                "max": round(float(minmax.max()), 2),
            },
        }
    })
