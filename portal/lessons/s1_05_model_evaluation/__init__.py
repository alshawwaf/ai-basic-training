"""
Lesson 1.5 — Model Evaluation
Flask Blueprint for the lesson on measuring a detector: baseline, confusion matrix,
precision and recall, ROC, threshold.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s1_05",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s1_05"
LESSON_TITLE = "Model Evaluation"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "The Baseline to Beat",
     "sub": "What a model scores for doing nothing, and why yours must be measured against it",
     "icon": "accuracy-trap"},
    {"id": 1, "title": "Confusion Matrix",
     "sub": "Sort every answer into four boxes: caught, missed, false alarm, rightly ignored",
     "icon": "confusion-matrix"},
    {"id": 2, "title": "Precision, Recall, F1",
     "sub": "Can you trust the alerts, and do you hear about the attacks?",
     "icon": "pr-formula"},
    {"id": 3, "title": "ROC Curve and AUC",
     "sub": "Compare models at every threshold, then look where you will run them",
     "icon": "roc-curve"},
    {"id": 4, "title": "Threshold Tuning",
     "sub": "Choose the setting from cost and workload, and explain it to a customer",
     "icon": "threshold-slider"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A vendor reports <strong>99.7% accuracy</strong>. In the test traffic, 0.2% of the events were attacks. What does the result prove?",
        "options": [
            "The product finds 99.7% of the attacks",
            "Nothing yet: a model that never raises an alert scores 99.8% on the same traffic",
            "The product raises false alarms on 0.3% of the events",
            "The test was too short to say anything",
        ],
        "answer": 1,
        "explanation": "With 0.2% attacks, always answering 'benign' is right 99.8% of the time. The product is even slightly below that baseline. It may still be useful, but only the attacks caught and the false alarms can show it.",
    },
    {
        "q": "A detector produces <strong>TP = 30, FP = 10, FN = 20, TN = 940</strong>. What are its precision and its recall?",
        "options": [
            "Precision 75%, recall 60%",
            "Precision 60%, recall 75%",
            "Precision 97%, recall 60%",
            "Precision 75%, recall 97%",
        ],
        "answer": 0,
        "explanation": "Precision looks at the 40 alerts: 30 / (30 + 10) = <strong>75%</strong>. Recall looks at the 50 attacks: 30 / (30 + 20) = <strong>60%</strong>. The 97% is the accuracy, (30 + 940) / 1,000, and it hides that 20 of 50 attacks were missed.",
    },
    {
        "q": "A firewall will block source addresses <strong>automatically</strong>, with no person in between. Which score should lead when you choose the detector?",
        "options": [
            "Recall, because missed attacks are always worse",
            "Accuracy, because the rule sees all traffic",
            "Precision, because every false hit cuts off real business traffic",
            "AUC, because the rule has no threshold",
        ],
        "answer": 2,
        "explanation": "Nobody checks the alert before it acts, so each false positive does damage at once. Precision leads here. With a person or a sandbox behind the alert, false alarms are affordable, and recall would lead.",
    },
    {
        "q": "A detector flags every single event. 5% of the events are attacks, so its precision is 0.05 and its recall 1.00. Why is its F1 only about 0.10?",
        "options": [
            "F1 ignores recall when the classes are uneven",
            "F1 is the plain average of the two, divided by five",
            "F1 also counts the true negatives",
            "F1 stays close to the weaker of the two scores, so one extreme cannot lift it",
        ],
        "answer": 3,
        "explanation": "F1 = 2 &times; 0.05 &times; 1.00 / 1.05 = 0.095. The plain average would be 0.525 and would sound acceptable. F1 is only high when precision and recall are both high.",
    },
    {
        "q": "Model X has an AUC of 0.92, model Y has 0.95. Why might you still choose <strong>X</strong>?",
        "options": [
            "A lower AUC means fewer false alarms",
            "X can catch more attacks at the false alarm rate you can afford",
            "AUC cannot compare two models on the same data",
            "An AUC above 0.93 is a sign of a faulty test",
        ],
        "answer": 1,
        "explanation": "AUC covers the whole curve, but you run the model at one point, usually near the left edge. X can be ahead exactly there. In the lab the tree has the lower AUC and still catches 81 attacks against 78 when 11 false alarms are allowed.",
    },
    {
        "q": "You lower the threshold of a trained model from 0.5 to 0.1 and change nothing else. What happens?",
        "options": [
            "The model learns to recognise more attacks",
            "Precision and recall both rise",
            "More attacks are caught, and more alerts are false",
            "The AUC falls, because there are more false alarms",
        ],
        "answer": 2,
        "explanation": "The scores stay the same; only the line between alert and silence moves. In the lab, recall rises from 0.77 to 0.92 and precision falls from 0.93 to 0.62. The AUC does not move, because it already covers every threshold.",
    },
]


# ── Reflect questions ───────────────────────────────────────────────────────

CHALLENGES = {
    0: {
        "q": "A malware detector is 99.9% accurate on telemetry where 0.05% of the events are malicious. How many threats does it catch?",
        "a": "You cannot tell. Take 1,000,000 events: 500 are malicious, and 99.9% accuracy allows 1,000 mistakes. These could be all 500 threats missed plus 500 false alarms, or no threat missed and 1,000 false alarms. Always answering 'benign' would score 99.95%, so the detector is even below the baseline. Ask for the <strong>attacks caught</strong> and the <strong>false alarms</strong>.",
    },
    1: {
        "q": "An IDS produced TP = 45, FP = 300, FN = 5, TN = 9,650. The vendor says: 'Only 3% false positives.' The analyst says: 'Nearly every alert is false.' Who is right?",
        "a": "Both. The vendor counts per <strong>benign event</strong>: 300 / 9,950 = 3%. The analyst counts per <strong>alert</strong>: 300 / 345 = 87%, so only about one alert in eight is real. The gap comes from the rare attacks. Recall is 45 / 50 = 90%, so the detection is good. The open question is who reads 345 alerts.",
    },
    2: {
        "q": "Model A has precision 0.95 and recall 0.60. Model B has precision 0.70 and recall 0.95. Which one do you use to quarantine phishing mail, and which one to block addresses automatically?",
        "a": "<strong>B for the mail.</strong> A missed phish can cost a password, and a mail held by mistake can be released. <strong>A for the blocking.</strong> No person checks before the rule acts, so a false hit cuts off real traffic. F1 prefers B (0.81 against 0.74), but it does not know what happens after a mistake. That is why the use case decides, not the score.",
    },
    3: {
        "q": "Model X has an AUC of 0.92, model Y has 0.95. With one false alarm allowed per 1,000 benign events, X catches 70% of the attacks and Y 55%. Which one do you recommend to a SOC, and how can the AUC disagree?",
        "a": "<strong>X</strong>, if the SOC really works at that limit. AUC is the area below the whole curve. Y collects most of its lead further to the right, where so many alerts would come in that nobody runs a detector there. Before you decide, check that the gap is not luck: with 100 attacks in the test, 15 points mean 15 attacks. Then compare again on more data.",
    },
    4: {
        "q": "A SOC can read 50 alerts a day. At threshold 0.3 the model raises 200 alerts and catches 95% of the attacks. At 0.6 it raises 30 and catches 40%. What do you recommend?",
        "a": "Neither value as it stands. At 0.6 six attacks in ten pass, and 20 places in the queue stay empty. At 0.3 most alerts are never read. First look for the threshold <strong>between them</strong> that gives about 50 alerts, and state how many attacks it misses. If that is too many, the limit is the team, not the model: automatic triage or a second check makes the lower threshold usable. Put both options to the customer as a day of work.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage1_classic_ml/05_model_evaluation"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_the_accuracy_trap/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_the_accuracy_trap/handson.md"),
        ("solution", "Solution", f"{_base}/1_the_accuracy_trap/solution_the_accuracy_trap.py")],
    1: [("lecture", "Lecture", f"{_base}/2_confusion_matrix/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_confusion_matrix/handson.md"),
        ("solution", "Solution", f"{_base}/2_confusion_matrix/solution_confusion_matrix.py")],
    2: [("lecture", "Lecture", f"{_base}/3_precision_recall_f1/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_precision_recall_f1/handson.md"),
        ("solution", "Solution", f"{_base}/3_precision_recall_f1/solution_precision_recall_f1.py")],
    3: [("lecture", "Lecture", f"{_base}/4_roc_and_auc/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_roc_and_auc/handson.md"),
        ("solution", "Solution", f"{_base}/4_roc_and_auc/solution_roc_and_auc.py")],
    4: [("lecture", "Lecture", f"{_base}/5_threshold_tuning/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/5_threshold_tuning/handson.md"),
        ("solution", "Solution", f"{_base}/5_threshold_tuning/solution_threshold_tuning.py")],
}


# ── Helper ──────────────────────────────────────────────────────────────────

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
    return render_template("s1_05/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s1_05/step_{n:02d}.html", **base_ctx(n))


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
