"""
Lesson 2.4 — Cross-Validation & Overfitting
Flask Blueprint for the three-way split, bias and variance, k-fold and validation curves.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s2_04",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s2_04"
LESSON_TITLE = "Cross-Validation & Overfitting"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "Train, Validation, Test",
     "sub": "Learn from one set, choose with a second, and open the third only once",
     "icon": "overfit-curve"},
    {"id": 1, "title": "Bias and Variance",
     "sub": "Too simple or too complex: two ways to be wrong, and how to tell them apart",
     "icon": "bias-variance"},
    {"id": 2, "title": "K-Fold Cross-Validation",
     "sub": "Five exams instead of one, and what their spread tells you",
     "icon": "kfold-bars"},
    {"id": 3, "title": "Validation Curve",
     "sub": "Sweep one setting and choose a value you can defend",
     "icon": "validation-curve"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A team tries 200 settings for a phishing filter and keeps the one with the best score on its <strong>test set</strong>. What is wrong with the score they report?",
        "options": [
            "It is too optimistic, because the test set helped to choose the winner",
            "It is too pessimistic, because 200 attempts wear a model out",
            "Nothing: the filter never trained on the test rows",
            "It only counts if all 200 settings are reported",
        ],
        "answer": 0,
        "explanation": "Training is not the only way to use data up. <strong>Choosing</strong> uses it up as well: the best of 200 attempts is partly the luckiest one. Choose with a validation set or with cross-validation, and open the test set once at the end.",
    },
    {
        "q": "A malware classifier scores 0.71 on its training data and 0.70 on validation data. What should you try first?",
        "options": [
            "Collect ten times more data of the same kind",
            "Make the model simpler",
            "Give the model more depth or better features",
            "Ship it, because the gap is only 0.01",
        ],
        "answer": 2,
        "explanation": "Both scores are low and close together. That is <strong>high bias</strong>: the model is too simple for the pattern. More of the same rows will not help a model that cannot even describe the rows it has. A small gap is only good news when the scores are high.",
    },
    {
        "q": "You train the same kind of deep tree on the logs of two different weeks. The two trees disagree on every fifth new connection. What does that show?",
        "options": [
            "High bias",
            "High variance",
            "A leak from the test set",
            "One of the weeks must contain an attack",
        ],
        "answer": 1,
        "explanation": "<strong>Variance</strong> means that the result depends on which sample the model happened to see. A deep tree also learns the accidents of its week, and every week has different accidents. A simpler tree, more data or a random forest calms it down.",
    },
    {
        "q": "In five-fold cross-validation, how often is each row used to score a model?",
        "options": [
            "Never: scoring needs separate data",
            "Five times",
            "It depends on the shuffle",
            "Exactly once",
        ],
        "answer": 3,
        "explanation": "The rows are cut into five folds, and each fold is the exam in <strong>one</strong> round. In the other four rounds the same row helps to train. So every row is judged once, always by a model that has not seen it.",
    },
    {
        "q": "Five folds score <code>[0.98, 0.71, 0.95, 0.96, 0.94]</code>. What is the best next step?",
        "options": [
            "Report the mean of 0.91 without a comment",
            "Drop the weak fold and report 0.96",
            "Look at the rows of the weak fold before you report anything",
            "Repeat with new shuffles until all folds are above 0.9",
        ],
        "answer": 2,
        "explanation": "One fold lies 23 points below the next lowest. Ordinary luck rarely does that. The fold may hold one attack family, one customer site or a batch of wrong labels. The <strong>spread</strong> is information: the mean alone would have hidden it.",
    },
    {
        "q": "On a validation curve, depth 6 scores 0.838 and depth 3 scores 0.832. The five folds at depth 6 spread by 0.019. Which choice is easiest to defend?",
        "options": [
            "Depth 6, because the highest mean always wins",
            "Depth 3, because it keeps up and is simpler",
            "Depth 20, because its training score is the best",
            "Neither, because the two scores must be equal first",
        ],
        "answer": 1,
        "explanation": "The difference is less than one point, far smaller than the spread between folds, so the curve cannot tell the two apart. Then the <strong>simpler</strong> model wins: it is easier to explain and has less room to memorise.",
    },
]


CHALLENGES = {
    0: {
        "q": "A supplier says: 'We tuned our detector for a month, and it now reaches 99% on the test set.' What is your first question, and why?",
        "a": "Ask: <strong>'Was that test set used while you were tuning?'</strong> If the team looked at it after every change, a month of choices has been fitted to it. The 99% then belongs to that set, not to new traffic. The fix is a <strong>third set</strong>: tune on validation data, and score once on data that no decision has touched. For a customer, the cleanest version is a sample that is newer than the model and that the supplier has never seen.",
    },
    1: {
        "q": "In the lab, a tree of depth 1 and a tree of depth 50 both reach 0.787 on validation data. How do you find out which problem each one has, and what do you change?",
        "a": "Look at the <strong>training score</strong>. The depth-1 tree has 0.767 there: it fails even on the data it learned from. That is <strong>high bias</strong>, and it needs more depth or better features. The depth-50 tree has 1.000: it knows its own data by heart and drops 0.213 on new data. That is <strong>high variance</strong>, and it needs less depth, more data or a random forest. The damage differs too. The first misses 64 of 200 attacks; the second raises 47 false alarms on 200 normal connections, against 21.",
    },
    2: {
        "q": "A colleague reports one number, 0.858, from a single 80/20 split. Cross-validation of the same model gives 0.837 ± 0.015. Which number do you give the customer, and what do you say about the other?",
        "a": "Give <strong>0.837 ± 0.015</strong>. It is the mean of five exams, and the spread says how much a single exam can move. The 0.858 is not wrong: it is one result, and it landed above all five folds. That is luck of the draw, not a better model. Say it like this: <strong>'Expect about 84%, give or take one or two points, on traffic like ours.'</strong> The last three words matter, because neither number says anything about traffic of another kind.",
    },
    3: {
        "q": "The validation curve peaks at depth 6. Your manager asks for depth 15, 'because more is better'. What do you answer?",
        "a": "Show the chart and point at two lines. At depth 15 the <strong>training score</strong> is 0.979, and that is the number that looks like progress. The <strong>validation score</strong> is 0.777, down from 0.838 at the peak. A tree with one single question scores the same 0.777. The extra depth went into memorising wrong labels. If the manager wants a real gain, offer a <strong>random forest</strong>: in the lab it reaches about 0.868 on the same data.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage2_intermediate/04_overfitting_crossval"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_overfitting_demo/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_overfitting_demo/handson.md"),
        ("solution", "Solution", f"{_base}/1_overfitting_demo/solution_overfitting_demo.py")],
    1: [("lecture", "Lecture", f"{_base}/2_bias_variance/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_bias_variance/handson.md"),
        ("solution", "Solution", f"{_base}/2_bias_variance/solution_bias_variance.py")],
    2: [("lecture", "Lecture", f"{_base}/3_kfold_crossval/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_kfold_crossval/handson.md"),
        ("solution", "Solution", f"{_base}/3_kfold_crossval/solution_kfold_crossval.py")],
    3: [("lecture", "Lecture", f"{_base}/4_validation_curve/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_validation_curve/handson.md"),
        ("solution", "Solution", f"{_base}/4_validation_curve/solution_validation_curve.py")],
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
    return render_template("s2_04/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s2_04/step_{n:02d}.html", **base_ctx(n))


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
