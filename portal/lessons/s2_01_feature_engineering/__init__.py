"""
Lesson 2.1 — Feature Engineering
Flask Blueprint: from a raw firewall log to a pipeline that predicts BLOCK.
"""

from itertools import combinations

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

ohe = OneHotEncoder(sparse_output=False, drop='first')
ohe.fit(raw_df[['protocol']])
ohe_names = list(ohe.get_feature_names_out(['protocol']))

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
            "median": round(float(np.median(bps_standard)), 3),
            "std": round(float(bps_standard.std()), 3),
            "min": round(float(bps_standard.min()), 2),
            "max": round(float(bps_standard.max()), 2),
        },
        "minmax": {
            "mean": round(float(bps_minmax.mean()), 3),
            "median": round(float(np.median(bps_minmax)), 3),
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

# ── Data for the Explore pages ────────────────────────────────────────────

# 20% of 2,000 rows are the test data; 123 of these 400 connections were blocked.
TEST_ROWS = 400
TEST_BLOCKED = int(train_test_split(raw_df['label'], test_size=0.2, random_state=42)[1].sum())


def counts(metrics):
    """Accuracy, blocked connections found and false alarms for one trained model."""
    found = round(metrics["rec"] * TEST_BLOCKED)
    wrong = TEST_ROWS - round(metrics["acc"] * TEST_ROWS)
    return {"acc": metrics["acc"], "found": found, "alarms": wrong - (TEST_BLOCKED - found)}


LOG_COLUMNS = ['timestamp', 'src_ip', 'dst_ip', 'src_port', 'dst_port', 'protocol',
               'bytes_sent', 'bytes_received', 'packets', 'duration_str', 'action']
NUMBER_COLUMNS = ['src_port', 'dst_port', 'bytes_sent', 'bytes_received', 'packets']

# The transformation plan: the accepted decisions, the best one first, and the reason.
PLAN = [
    {"name": "bytes_sent", "example": "1758", "ok": ["use"],
     "why": "A number, and more means more. It can go in as it is."},
    {"name": "duration_str", "example": "0.94s", "ok": ["parse"],
     "why": "The number is there, but the letter s makes it text. Cut it off and convert."},
    {"name": "protocol", "example": "TCP", "ok": ["translate"],
     "why": "A name. It becomes one yes-or-no column for each protocol."},
    {"name": "dst_port", "example": "22", "ok": ["translate"],
     "why": "A name written in digits. Port 3389 is not more than port 80, so it becomes a risk score."},
    {"name": "action", "example": "ALLOW", "ok": ["drop"],
     "why": "This is the answer. With it in the table the model copies instead of learning."},
    {"name": "timestamp", "example": "2024-01-15 08:00:00", "ok": ["parse"],
     "why": "Hour and weekday are inside the text. Take them out and derive working hours."},
    {"name": "packets", "example": "7", "ok": ["use"],
     "why": "A count, and more means more. It can go in as it is."},
    {"name": "src_ip", "example": "192.168.1.191", "ok": ["translate"],
     "why": "A name. Its properties carry the meaning: private or public, which subnet."},
    {"name": "src_port", "example": "53815", "ok": ["drop", "use"],
     "why": "The client picks it almost at random, so it rarely says anything. Keeping it does little harm."},
    {"name": "bytes_received", "example": "615", "ok": ["use"],
     "why": "A number, and more means more. It also helps to build the ratio later."},
    {"name": "dst_ip", "example": "138.230.0.50", "ok": ["translate"],
     "why": "A name. Ask what is known about it: private, own network, on a list of bad hosts."},
]


def log_histograms(names, n_bins=26):
    """Share of allowed and blocked connections per value range, on a logarithmic scale."""
    out = {}
    for name in names:
        values = np.log10(raw_df[name].values)
        edges = np.linspace(values.min(), values.max(), n_bins + 1)
        out[name] = {"lo": float(edges[0]), "hi": float(edges[-1]),
                     "median": float(np.median(values))}
        for key, label in (("allow", 0), ("block", 1)):
            n, _ = np.histogram(values[raw_df['label'].values == label], bins=edges)
            out[name][key] = [round(float(v), 4) for v in n / n.sum()]
    return out


def connection(i):
    r = raw_df.iloc[i]
    return {"row": i, "protocol": r["protocol"], "dst_port": int(r["dst_port"]),
            "bytes_sent": int(r["bytes_sent"]), "bytes_received": int(r["bytes_received"]),
            "packets": int(r["packets"]), "duration_str": r["duration_str"], "action": r["action"]}


def pipeline_numbers():
    """What the pipeline of lab 4 has learned: mean, spread, weights."""
    X = pd.concat([raw_df[LAB_ENGINEERED], proto_dummies], axis=1)
    X_tr, _, y_tr, _ = train_test_split(X, raw_df['label'], test_size=0.2, random_state=42)
    scaler = StandardScaler().fit(X_tr)
    model = LogisticRegression(max_iter=1000).fit(scaler.transform(X_tr), y_tr)
    return {"names": list(X.columns),
            "mean": [float(v) for v in scaler.mean_], "scale": [float(v) for v in scaler.scale_],
            "weight": [float(v) for v in model.coef_[0]], "start": float(model.intercept_[0])}


# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "The Raw Log",           "sub": "What a model can read, and where it stops", "icon": "raw-log"},
    {"id": 1, "title": "Transformation Plan",    "sub": "Use, parse, translate or drop",             "icon": "transform-plan"},
    {"id": 2, "title": "Parse Hidden Numbers",   "sub": "From text to speed, rate and direction",    "icon": "string-to-number"},
    {"id": 3, "title": "Security Knowledge",     "sub": "Turn what you know into a column",          "icon": "port-shield"},
    {"id": 4, "title": "Encode Categories",      "sub": "Names become numbers without a false order", "icon": "category-encode"},
    {"id": 5, "title": "The Scaling Problem",    "sub": "When one column drowns out the rest",       "icon": "scaling-axis"},
    {"id": 6, "title": "Feature Impact",         "sub": "Which features earn their place",           "icon": "bar-ranked"},
    {"id": 7, "title": "The Full Pipeline",      "sub": "Send live traffic through the same steps",  "icon": "pipeline-flow"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A customer says: <em>'We have all firewall logs in our SIEM, so we can add AI to it.'</em> What is still missing?",
        "options": [
            "Nothing. A model reads log lines the way an analyst does",
            "Someone has to turn the fields into numbers that carry the right meaning",
            "The logs must first be converted from text into pictures",
            "At least one year of logs, whatever the fields look like",
        ],
        "answer": 1,
        "explanation": "A model calculates, so <code>TCP</code>, <code>0.94s</code> and <code>192.168.1.191</code> stop it with an error. The digits are not safe either: port 3389 is a name, not a quantity. Turning fields into meaningful numbers is <strong>feature engineering</strong>.",
    },
    {
        "q": "A first model on real logs predicts BLOCK or ALLOW with 99.9% accuracy on the test data. One feature is <code>matched_rule</code>, the firewall rule that decided. What is the most likely reason for the score?",
        "options": [
            "The algorithm suits the data very well",
            "The test set is too large",
            "The feature is only known after the verdict, so the model reads the answer",
            "Rule names were not scaled",
        ],
        "answer": 2,
        "explanation": "This is <strong>data leakage</strong>. The test data holds the same field, so the test score looks perfect as well. On live traffic the field is still empty when the model has to decide. Ask of every column: would I know this value at that moment?",
    },
    {
        "q": "Two connections both sent 50,000 bytes. One client received 2 MB in return, the other received 300 bytes. Which feature tells them apart?",
        "options": [
            "<code>bytes_sent</code>",
            "<code>bytes_ratio</code>, sent divided by received",
            "<code>src_port</code>",
            "<code>protocol</code>",
        ],
        "answer": 1,
        "explanation": "The ratio shows the <strong>direction</strong> of the data: far below 1 for the download, far above 100 for the one-way upload. The upload may still be a harmless backup, but it is the row to look at. In the lab the ratio follows BLOCK more closely than either byte count.",
    },
    {
        "q": "You encode protocols as <code>ICMP=0, TCP=1, UDP=2</code> for a linear model. The firewall blocks much ICMP, little TCP and much UDP. What goes wrong?",
        "options": [
            "The model needs numbers that start at 1",
            "The script stops with an error",
            "The model can only rise or fall evenly from 0 to 2, so it cannot learn high, low, high",
            "Nothing, the numbers are only labels to the model",
        ],
        "answer": 2,
        "explanation": "A linear model has one weight for the column and must place TCP halfway between the others. <strong>One-hot encoding</strong> gives each protocol its own column and weight. In the lab that lifts accuracy from 0.755 to 0.807, and the shortcut raises no warning.",
    },
    {
        "q": "One connection in the training data is a hundred times faster than all others. What does <code>MinMaxScaler</code> do to <code>bytes_per_second</code>?",
        "options": [
            "It removes the extreme row",
            "It gives that row 1.0 and presses all others into about the lowest hundredth of the scale",
            "It stops with an error",
            "It leaves the other rows spread evenly from 0 to 1",
        ],
        "answer": 1,
        "explanation": "The largest value sets the top of the scale, so the normal rows end up between 0 and about 0.01. <code>StandardScaler</code> squeezes them too, but has no upper limit. When a few giants rule a column, take the logarithm first or use <code>RobustScaler</code>.",
    },
    {
        "q": "A model scores 0.868 in the lab. In production it answers BLOCK for every connection. No error appears. What should you check first?",
        "options": [
            "Whether the live rows pass through the scaler that was fitted in training",
            "Whether the model file is large enough",
            "Whether the firewall sends enough connections",
            "Whether a random forest would do better",
        ],
        "answer": 0,
        "explanation": "Without the scaler, a speed of 3,700 bytes per second looks gigantic to a model that learned on values around 0. In the lab accuracy falls to 0.308. A <strong>pipeline</strong> stores scaler and model as one object, so the step cannot be forgotten.",
    },
]


CHALLENGES = {
    0: {
        "q": "You drop every text column and train on the five number columns. The script runs without an error. Why is that not good enough?",
        "a": "In this step such a model finds <strong>32 of 123</strong> blocked connections. The dropped columns held the protocol, the time and the duration. And one column that stayed misleads: <code>dst_port</code> has the right type and the wrong meaning, because a port number is a name written in digits. No error only means that the model could calculate.",
    },
    1: {
        "q": "A customer's log has a field <code>threat_severity</code>. The firewall fills it in when it blocks a session. Would you use it to predict BLOCK?",
        "a": "No. The value appears <strong>together with the verdict</strong>, so the model would read the answer. The test score would be close to perfect, because the test rows hold the field as well. On live traffic it is still empty at the moment of the decision. This is <strong>data leakage</strong>, and it hides in fields that look harmless.",
    },
    2: {
        "q": "The highest packet rate in the log is 200 packets per second. Would you open an incident for it?",
        "a": "Not before reading the row: it is <strong>two packets in 0.01 seconds</strong>. The division is correct, but a tiny duration makes any rate look huge. Print the largest values of a new feature and look at the rows behind them. A flood shows a high rate <strong>and</strong> many packets.",
    },
    3: {
        "q": "A company runs its own servers over SSH all day. Would you keep the score 3 for port 22?",
        "a": "Probably not. The score says how unusual and risky a port is <strong>in this network</strong>, so 1 or 2 may fit better inside the company. SSH that arrives from the internet could still get a high score. Write down the reason next to each number, and do not copy the scores from the test labels: that would be leakage.",
    },
    4: {
        "q": "The encoder was fitted on TCP, UDP and ICMP and drops the ICMP column. A GRE packet arrives, and unknown values are ignored. What does the model see?",
        "a": "It sees <strong>0 and 0</strong>, which is exactly the code for ICMP. The model therefore treats GRE like ICMP, and nothing warns you. If you keep all three columns, ICMP is 0, 0, 1 and GRE is 0, 0, 0, so the two stay apart. For live traffic, keep all columns.",
    },
    5: {
        "q": "Your training data holds one backup job that is far faster than everything else. Should you delete the row before you scale?",
        "a": "Not by reflex. In network data the extreme rows are often the interesting ones, and the same backup will run again next week. Change the <strong>scale</strong> instead: take the logarithm of the speed, or use <code>RobustScaler</code>, which works with the median. Delete a row only when the measurement itself is wrong.",
    },
    6: {
        "q": "<code>bytes_per_second</code> has a clear link with BLOCK (correlation 0.32). Yet the full set of engineered features loses only 0.008 without it. How can both be true?",
        "a": "A correlation looks at one column alone. Removing the column shows what it <strong>adds to the others</strong>. <code>packet_rate</code> and <code>bytes_ratio</code> already tell much of the same story, so little is lost. And 0.008 is three connections out of 400, which another split of the data could turn around.",
    },
    7: {
        "q": "The live system calls <code>fit_transform</code> on each new connection instead of <code>transform</code>. What does the model answer, and why?",
        "a": "It answers <strong>ALLOW for every connection</strong>. The scaler learns its mean from one row, so the mean is the row itself and every feature becomes 0. All connections look the same, and the model falls back on its starting value. Fit once on the training data and save scaler and model as one pipeline.",
    },
}


# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage2_intermediate/01_feature_engineering"

# One lecture per step. The four labs each serve one or two neighbouring steps.
MATERIALS = {
    0: [("lecture", "The Raw Log", f"{_base}/1_why_raw_logs_fail/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_why_raw_logs_fail/handson.md"),
        ("solution", "Solution", f"{_base}/1_why_raw_logs_fail/solution_why_raw_logs_fail.py")],
    1: [("lecture", "Transformation Plan", f"{_base}/1b_transformation_plan/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_why_raw_logs_fail/handson.md"),
        ("solution", "Solution", f"{_base}/1_why_raw_logs_fail/solution_why_raw_logs_fail.py")],
    2: [("lecture", "Parse Hidden Numbers", f"{_base}/2_numeric_feature_extraction/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_numeric_feature_extraction/handson.md"),
        ("solution", "Solution", f"{_base}/2_numeric_feature_extraction/solution_numeric_feature_extraction.py")],
    3: [("lecture", "Security Knowledge", f"{_base}/2b_security_knowledge/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_numeric_feature_extraction/handson.md"),
        ("solution", "Solution", f"{_base}/2_numeric_feature_extraction/solution_numeric_feature_extraction.py")],
    4: [("lecture", "Encode Categories", f"{_base}/3_categorical_encoding/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_categorical_encoding/handson.md"),
        ("solution", "Solution", f"{_base}/3_categorical_encoding/solution_categorical_encoding.py")],
    5: [("lecture", "The Scaling Problem", f"{_base}/4_scaling_and_validation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_scaling_and_validation/handson.md"),
        ("solution", "Solution", f"{_base}/4_scaling_and_validation/solution_scaling_and_validation.py")],
    6: [("lecture", "Feature Impact", f"{_base}/4b_feature_impact/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_scaling_and_validation/handson.md"),
        ("solution", "Solution", f"{_base}/4_scaling_and_validation/solution_scaling_and_validation.py")],
    7: [("lecture", "The Full Pipeline", f"{_base}/5_full_pipeline/lecture.md")],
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
        ctx["columns"] = LOG_COLUMNS
        ctx["number_columns"] = NUMBER_COLUMNS
        ctx["log_rows"] = [{c: str(r[c]) for c in LOG_COLUMNS}
                           for _, r in raw_df[LOG_COLUMNS].head(5).iterrows()]
        # One trained model for every choice of number columns
        ctx["fits"] = {",".join(c): counts(train_with_features(list(c), protocol=False))
                       for size in range(1, len(NUMBER_COLUMNS) + 1)
                       for c in combinations(NUMBER_COLUMNS, size)}

    elif n == 1:
        ctx["plan"] = PLAN

    elif n == 2:
        fastest = int(raw_df['bytes_per_second'].idxmax())
        ctx["picks"] = {"first": connection(0), "rdp": connection(6), "fastest": connection(fastest),
                        "short": connection(16), "zero": connection(47)}
        ctx["others"] = [connection(i) for i in range(100, 160)]
        ctx["hist"] = log_histograms(['bytes_per_second', 'packet_rate', 'bytes_ratio'])

    elif n == 3:
        by_port = raw_df.groupby('dst_port')['label']
        ctx["ports"] = [{"port": int(p), "score": PORT_RISK_MAP[p], "n": int(g.size), "blocked": int(g.sum())}
                        for p, g in by_port]
        ctx["raw_link"] = round(float(raw_df['dst_port'].corr(raw_df['label'])), 2)
        # A week in blocks of three hours: [connections, blocked]
        week = raw_df.groupby([timestamps.dayofweek, timestamps.hour // 3])['label'].agg(['size', 'sum'])
        ctx["week"] = [[[int(v) for v in week.loc[(day, block)]] for block in range(8)] for day in range(7)]

    elif n == 4:
        shares = raw_df.groupby('protocol')['label'].mean()
        names = [str(p) for p in shares.index]                      # ICMP, TCP, UDP: the order of the codes
        by_code = LogisticRegression().fit(raw_df[['protocol_label']].values, raw_df['label'])
        by_column = LogisticRegression().fit(proto_dummies.values.astype(float), raw_df['label'])
        columns = np.array([[name == "TCP", name == "UDP"] for name in names], dtype=float)
        ctx["enc"] = {
            "names": names,
            "blocked": [round(float(v) * 100, 1) for v in shares],
            "by_code": [round(float(v) * 100, 1) for v in by_code.predict_proba([[0], [1], [2]])[:, 1]],
            "by_column": [round(float(v) * 100, 1) for v in by_column.predict_proba(columns)[:, 1]],
        }

    elif n == 5:
        ctx["scaling"] = scaling_comparison
        ordered = np.sort(raw_df['bytes_per_second'].values)
        ctx["speed"] = {"min": float(ordered[0]), "second": float(ordered[-2]), "max": float(ordered[-1])}

    elif n == 6:
        ctx["all_features"] = ALL_FEATURES

    elif n == 7:
        ctx["pipe"] = pipeline_numbers()
        ctx["port_scores"] = PORT_RISK_MAP
        ctx["rows"] = [connection(i) for i in (0, 6, 5)]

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
