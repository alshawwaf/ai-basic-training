"""
Lesson 1.1 — What is Machine Learning?
Flask Blueprint for the interactive digits dataset explorer.
"""

import numpy as np
import pandas as pd
from flask import Blueprint, render_template, jsonify, request
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

bp = Blueprint(
    "s1_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s1_01"
LESSON_TITLE = "What is Machine Learning?"

# ── Load and pre-compute at import time ─────────────────────────────────────

digits = load_digits()
X_all, y_all = digits.data, digits.target

averages = {}
for d in range(10):
    averages[d] = digits.images[digits.target == d].mean(axis=0).tolist()

pixel_std = digits.data.std(axis=0).reshape(8, 8).tolist()

df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
# Three pixels are 0 in every image: their correlation is undefined, count it as 0
corr_flat = df.corr()["target"].abs().drop("target").fillna(0).values
correlations = corr_flat.reshape(8, 8).tolist()

class_counts = [(digits.target == d).sum().item() for d in range(10)]

pair_similarities = []
for i in range(10):
    for j in range(i + 1, 10):
        diff = np.abs(np.array(averages[i]) - np.array(averages[j])).mean() / 16
        pair_similarities.append({"a": i, "b": j, "sim": round(1 - diff, 3)})
pair_similarities.sort(key=lambda x: x["sim"], reverse=True)

# ── One rule on one pixel (step 0): how many 3s and 9s hold 0, 1, ... 16 there ──

RULE_PIXEL = 36  # row 4, column 4
rule_demo = {
    "pixel": RULE_PIXEL,
    "three": np.bincount(X_all[y_all == 3][:, RULE_PIXEL].astype(int), minlength=17).tolist(),
    "nine": np.bincount(X_all[y_all == 9][:, RULE_PIXEL].astype(int), minlength=17).tolist(),
    "avg3": averages[3],
    "avg9": averages[9],
}

# ── A small trained model that answers in the browser (steps 1 and 8) ────────
# Trained on 1,437 images; it names 345 of the other 360 correctly.

_X_tr, _X_te, _y_tr, _y_te = train_test_split(X_all, y_all, test_size=0.2, random_state=42, stratify=y_all)
_digit_model = LogisticRegression(max_iter=3000).fit(_X_tr, _y_tr)
digit_model = {"w": _digit_model.coef_.round(3).tolist(), "b": _digit_model.intercept_.round(3).tolist()}

# ── Accuracy trap cache ─────────────────────────────────────────────────────

trap_cache = {}


def compute_trap_metrics(cls, pct):
    key = (cls, pct)
    if key in trap_cache:
        return trap_cache[key]

    mask_target = y_all == cls
    idx_target = np.where(mask_target)[0]
    idx_other = np.where(~mask_target)[0]

    keep = max(1, int(len(idx_target) * (1 - pct / 100)))
    np.random.seed(42)
    idx_keep = np.concatenate([
        np.random.choice(idx_target, size=keep, replace=False),
        idx_other,
    ])

    X = X_all[idx_keep]
    y = (y_all[idx_keep] == cls).astype(int)

    if y.sum() < 2:
        result = {"acc": round(1 - y.mean(), 3), "prec": 0, "rec": 0, "f1": 0,
                  "n_target": int(y.sum()), "n_total": len(y)}
        trap_cache[key] = result
        return result

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3,
                                                random_state=42, stratify=y)
    model = LogisticRegression(max_iter=200, solver="lbfgs", random_state=42)
    model.fit(X_tr, y_tr)
    y_pred = model.predict(X_te)

    result = {
        "acc": round(accuracy_score(y_te, y_pred), 3),
        "prec": round(precision_score(y_te, y_pred, zero_division=0), 3),
        "rec": round(recall_score(y_te, y_pred, zero_division=0), 3),
        "f1": round(f1_score(y_te, y_pred, zero_division=0), 3),
        "n_target": keep,
        "n_total": len(idx_keep),
    }
    trap_cache[key] = result
    return result


for pct in range(0, 100, 5):
    compute_trap_metrics(8, pct)

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "What is Machine Learning?", "sub": "Rules that a program finds in examples", "icon": "first-look"},  # mag glass over a 3x3 sample
    {"id": 1, "title": "Pixels Are Numbers",  "sub": "Draw a digit and see what the model receives", "icon": "draw-digit"},  # pixel-art "1" inside a grid
    {"id": 2, "title": "Spot the Difference", "sub": "Which digits will a model mix up?",  "icon": "spot-difference"},   # two grids with ≠ between
    {"id": 3, "title": "Dataset Shape",       "sub": "1,797 rows, 64 features, one label", "icon": "dataset-shape"},     # rows×cols table outline
    {"id": 4, "title": "Useless Pixels",      "sub": "What a column says when it never changes", "icon": "useless-pixels"},    # lit center, X-marked edges
    {"id": 5, "title": "Class Balance",       "sub": "Few examples of the thing you look for", "icon": "class-balance"},     # uneven bar chart
    {"id": 6, "title": "Accuracy Trap",       "sub": "99% correct, and nothing found",     "icon": "accuracy-trap"},     # warning triangle with "99%"
    {"id": 7, "title": "Pixel Importance",    "sub": "Where to look first, and what a ranking misses", "icon": "pixel-importance"},  # bullseye + crosshair
    {"id": 8, "title": "Model's Eye View",    "sub": "You against the model, numbers only", "icon": "model-eye-view"},    # rows of monospace numbers
]

# ── Quiz ────────────────────────────────────────────────────────────────────
# Six multiple-choice questions, one for each main idea of the lesson. Rendered
# by portal/templates/quiz.html via the /quiz route below.

QUIZ = [
    {
        "q": "You let a program find the best limit for telling a 3 from a 9. What did it need besides the images?",
        "options": [
            "A person who describes the shape of each digit",
            "The right answer for every image it learned from",
            "A rule to start from",
            "A faster computer than yours",
        ],
        "answer": 1,
        "explanation": "It tried each limit and compared the results with the <strong>labels</strong>, the known answers. That is the whole exchange in this kind of machine learning: you provide examples with answers, the program finds the rule. If the labels are wrong, the rule will be wrong too.",
    },
    {
        "q": "What does the model receive when it reads one of the 8 by 8 digit images?",
        "options": [
            "A small picture file, such as a PNG",
            "The strokes in the order they were written",
            "A grid that it scans for lines and curves",
            "One row of 64 numbers, always in the same order",
        ],
        "answer": 3,
        "explanation": "The image becomes <strong>one flat row of 64 numbers</strong>. The model does not know which pixels are neighbours, but it relies on each place keeping its meaning. Move the digit by one square and most numbers land in the wrong column: correct answers fell from 96% to 43%.",
    },
    {
        "q": "In a log table, the field <code>new_country</code> is true for 1 login in 1,000, so its standard deviation is close to 0. What do you do with it?",
        "options": [
            "Ask what it says on the rare day it is true, and test the model with and without it",
            "Drop it, because it hardly ever changes",
            "Drop it, because yes/no fields cannot be used",
            "Multiply it by 1,000 so that it varies more",
        ],
        "answer": 0,
        "explanation": "A column that <strong>never</strong> changes can go at no cost, like the three empty pixels. A column that <strong>rarely</strong> changes may hold the best clue of all. Standard deviation tells you how much a field moves, not whether it moves for a good reason.",
    },
    {
        "q": "Your malware detector reports <strong>99% accuracy</strong> on data in which 1% of the files are malicious. What does that tell you?",
        "options": [
            "It finds 99% of the malware",
            "One alarm in 100 is false",
            "Nothing yet: a detector that always says 'benign' scores 99% as well",
            "The model has seen too much malware in training",
        ],
        "answer": 2,
        "explanation": "This is the <strong>accuracy trap</strong>. With 1% malware, 'benign' for everything is 99% correct and finds nothing. Ask for <em>recall</em> (how much of the malware was caught) and <em>precision</em> (how many alarms were real).",
    },
    {
        "q": "The average 1 and the average 8 differ in only a few pixels. What do you expect from a model?",
        "options": [
            "It refuses to answer for these two digits",
            "It tends to mix up 1 and 8 more often than most other pairs",
            "It gets exactly half of the 1s and 8s wrong",
            "It confuses them less, because it looks more closely",
        ],
        "answer": 1,
        "explanation": "Few differing pixels mean few clues. In 20 rounds of training this pair led the list with 39 of 267 mistakes. It is a tendency, not a law: 5 and 9 came second, although their averages are less alike.",
    },
    {
        "q": "<code>pixel_43</code> has a correlation of 0.01 with the digit. Why can it still be useful?",
        "options": [
            "A correlation near 0 is the best possible value",
            "It is the brightest pixel in every image",
            "It cannot, a value near 0 proves that it is noise",
            "It is nearly full for a 4 and nearly empty for a 9, and correlation only sees steady rises or falls",
        ],
        "answer": 3,
        "explanation": "Correlation looks for a <strong>straight line</strong> from 0 to 9. The ink in this pixel goes up and down, so the value is near 0, yet it separates a 4 from a 9 very well. Use correlation to decide where to look first, and a test with and without the field to decide what stays.",
    },
]


CHALLENGES = {
    0: {
        "q": "In Explore, the program found the best limit for telling a 3 from a 9. Which part of that game was the algorithm, and which part was the model? What would you have to do to separate a 4 from a 7 instead?",
        "a": "The <strong>algorithm</strong> is the method: try all 17 limits, compare each result with the known answers, keep the best. The <strong>model</strong> is what stays behind, here a single number. For 4 and 7 you change neither the idea nor the program. You give it other examples with their labels, and it finds another number.",
    },
    1: {
        "q": "In Explore, copy the real digit and change one pixel. Then push the digit one square to the right. Which of the two changes hurts the model more, and why?",
        "a": "One changed pixel hardly matters, because the model adds up 64 small contributions. The move changes most of the 64 numbers at once: every value now stands in a column that means something else. In our tests one random pixel changed fewer than 2 answers in 100. The move cut correct answers from 96% to 43%.",
    },
    2: {
        "q": "In Explore, find the pair with the highest similarity and the pair with the lowest. What do the pictures of the averages show you about the reason?",
        "a": "The highest is <strong>3 and 9</strong> with 90%: both have the curve at the top and the stroke down the right side. The lowest is <strong>3 and 4</strong> with 75%: the 4 puts its first stroke on the left, where a 3 stays empty. The closer two averages are, the fewer pixels are left to tell them apart.",
    },
    3: {
        "q": "In Explore, type 1797 as the row number and press Enter. What happens, and why, although the dataset has 1,797 images?",
        "a": "You get an error. Counting starts at 0, so the first image is row 0 and the last one is row 1796. The same habit applies to the columns: 64 features are <code>pixel_0</code> to <code>pixel_63</code>. Mistakes by one are common when people cut a table into parts.",
    },
    4: {
        "q": "In Explore, move the limit from 0 to 3, then to 6. How many pixels are left each time, and what does it cost? Where would you stop?",
        "a": "At 3.0 there are 44 pixels left and the model loses almost nothing. At 6.0 only 11 are left, and correct answers fall from 96% to 85%. A sensible stop is just before the curve bends, around 3. This is <strong>feature selection</strong>: the quietest columns go for free, after that you pay.",
    },
    5: {
        "q": "In Explore, choose the digit 5 and remove 95% of it. How many 5s are left for the test, and what could you honestly say about a detector tested with them?",
        "a": "Nine 5s are left, about three of them for the test. The detector can find none, one, two or all three, so its result can only be 0%, 33%, 67% or 100%. One lucky hit moves it by a third. The honest answer is: we do not know yet, we need more examples. Meanwhile a detector that never says 5 is right for 99.4% of all images.",
    },
    6: {
        "q": "In Explore, stay with the digit 8. At which share removed does recall first fall below 50%, and what does accuracy do at that point? Then try the digit 0.",
        "a": "At <strong>85%</strong> removed, recall is 38% (3 of 8 found) while accuracy has risen to 98%. At 95% it finds none and scores 99.4%. The rarer the 8, the less it costs the model to ignore it. The digit 0 keeps its recall even at 95%, because its shape is so different. So the size of the damage has to be measured each time.",
    },
    7: {
        "q": "In Explore, set the limit to 0.20 and play all ten digits. Can you still read them? And why does the model on the rejected pixels do so well?",
        "a": "Only 8 pixels are left, too few for you, and the model on them gets 69% right. The 56 rejected pixels reach 95%. Each of them is a weak clue, but they are clues about different things, and together they cover the whole digit. A ranking of single features cannot show that. Only a test with and without them can.",
    },
    8: {
        "q": "In Explore, roll random numbers a few times. The model always names a digit, often with great confidence. What does that confidence measure, and what would you add around the model in a real product?",
        "a": "It compares the ten digits <em>with each other</em>: which one fits best. It says nothing about whether the input is a digit at all. So a product needs a check in front: are all values in the possible range, does the row look like the training data? For a detection model that means catching broken log lines before they are scored.",
    },
}


# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage1_classic_ml/01_what_is_ml"
_ex = f"{_base}/2_coding_exercises"

# Every step has its own lecture and lab. There are five solution scripts:
# solution_what_model_sees.py is built over three steps (Pixels Are Numbers,
# Pixel Importance, Model's Eye View) and solution_class_balance.py over two
# (Class Balance, Accuracy Trap).
MATERIALS = {
    0: [("lecture", "What is Machine Learning?", f"{_ex}/0_what_is_ml/lecture.md")],
    1: [("lecture", "Pixels Are Numbers", f"{_ex}/5_what_model_sees/lecture.md"),
        ("lab", "Lab: Pixels Are Numbers", f"{_ex}/5_what_model_sees/handson.md"),
        ("solution", "Solution", f"{_ex}/5_what_model_sees/solution_what_model_sees.py")],
    2: [("lecture", "Spot the Difference", f"{_ex}/4_visualise/lecture.md"),
        ("lab", "Lab: Spot the Difference", f"{_ex}/4_visualise/handson.md"),
        ("solution", "Solution", f"{_ex}/4_visualise/solution_visualise.py")],
    3: [("lecture", "Dataset Shape", f"{_ex}/1_loading_data/lecture.md"),
        ("lab", "Lab: Dataset Shape", f"{_ex}/1_loading_data/handson.md"),
        ("solution", "Solution", f"{_ex}/1_loading_data/solution_loading_data.py")],
    4: [("lecture", "Useless Pixels", f"{_ex}/2_statistics/lecture.md"),
        ("lab", "Lab: Useless Pixels", f"{_ex}/2_statistics/handson.md"),
        ("solution", "Solution", f"{_ex}/2_statistics/solution_statistics.py")],
    5: [("lecture", "Class Balance", f"{_ex}/3_class_balance/lecture.md"),
        ("lab", "Lab: Class Balance", f"{_ex}/3_class_balance/handson.md"),
        ("solution", "Solution", f"{_ex}/3_class_balance/solution_class_balance.py")],
    6: [("lecture", "Accuracy Trap", f"{_ex}/6_accuracy_trap/lecture.md"),
        ("lab", "Lab: Accuracy Trap", f"{_ex}/6_accuracy_trap/handson.md"),
        ("solution", "Solution", f"{_ex}/3_class_balance/solution_class_balance.py")],
    7: [("lecture", "Pixel Importance", f"{_ex}/7_pixel_importance/lecture.md"),
        ("lab", "Lab: Pixel Importance", f"{_ex}/7_pixel_importance/handson.md"),
        ("solution", "Solution", f"{_ex}/5_what_model_sees/solution_what_model_sees.py")],
    8: [("lecture", "Model's Eye View", f"{_ex}/8_model_eye_view/lecture.md"),
        ("lab", "Lab: Model's Eye View", f"{_ex}/8_model_eye_view/handson.md"),
        ("solution", "Solution", f"{_ex}/5_what_model_sees/solution_what_model_sees.py")],
}


# ── Helper to build template context ────────────────────────────────────────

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


# ── Routes ──────────────────────────────────────────────────────────────────

@bp.route("/")
def index():
    return render_template("s1_01/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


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


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404

    ctx = base_ctx(n)

    if n == 0:
        idx = np.random.randint(len(digits.images))
        ctx["image"] = digits.images[idx].tolist()
        ctx["label"] = int(digits.target[idx])
        ctx["flat"] = digits.data[idx].astype(int).tolist()
        ctx["rule"] = rule_demo

    elif n == 1:
        sample_7 = digits.images[digits.target == 7][0].astype(int).tolist()
        ctx["real_digit"] = sample_7
        ctx["model"] = digit_model

    elif n == 2:
        ctx["averages"] = averages
        ctx["pairs"] = pair_similarities

    elif n == 3:
        ctx["shape"] = list(digits.data.shape)
        ctx["n_samples"] = len(digits.data)

    elif n == 4:
        ctx["pixel_std"] = pixel_std

    elif n == 5:
        ctx["class_counts"] = class_counts

    elif n == 7:
        ctx["correlations"] = correlations
        ctx["averages"] = averages

    elif n == 8:
        ctx["model"] = digit_model
        idx = np.random.randint(len(digits.images))
        ctx["flat"] = digits.data[idx].astype(int).tolist()
        ctx["image"] = digits.images[idx].tolist()
        ctx["label"] = int(digits.target[idx])

    return render_template(f"s1_01/step_{n:02d}.html", **ctx)


# ── API endpoints ───────────────────────────────────────────────────────────

@bp.route("/api/random-digit")
def api_random_digit():
    idx = np.random.randint(len(digits.images))
    return jsonify({
        "image": digits.images[idx].tolist(),
        "flat": digits.data[idx].astype(int).tolist(),
        "label": int(digits.target[idx]),
    })


@bp.route("/api/random-digit/<int:d>")
def api_random_digit_class(d):
    if d < 0 or d > 9:
        return jsonify({"error": "Digit must be 0-9"}), 400
    indices = np.where(digits.target == d)[0]
    idx = np.random.choice(indices)
    return jsonify({
        "image": digits.images[idx].astype(int).tolist(),
        "flat": digits.data[idx].astype(int).tolist(),
        "label": int(digits.target[idx]),
    })


@bp.route("/api/sample/<int:idx>")
def api_sample(idx):
    if idx < 0 or idx >= len(digits.data):
        return jsonify({"error": f"Index must be 0–{len(digits.data) - 1}"}), 400
    return jsonify({
        "image": digits.images[idx].tolist(),
        "flat": digits.data[idx].astype(int).tolist(),
        "label": int(digits.target[idx]),
    })


@bp.route("/api/trap-all")
def api_trap_all():
    cls = int(request.args.get("cls", 8))
    results = {}
    for pct in range(0, 100, 5):
        results[str(pct)] = compute_trap_metrics(cls, pct)
    return jsonify(results)
