"""
Lesson 1.2 — Linear Regression
Flask Blueprint for the server response-time regression workshop.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s1_02",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s1_02"
LESSON_TITLE = "Linear Regression"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "Understanding Regression",
     "sub": "Is the answer a number or a label, and does a line fit?",
     "icon": "regression-line"},
    {"id": 1, "title": "What Is a Model?",
     "sub": "Two numbers: set them by hand, then let the algorithm try",
     "icon": "model-knobs"},
    {"id": 2, "title": "Train / Test Split",
     "sub": "Hidden rows show who has learned and who has memorised",
     "icon": "train-test-split"},
    {"id": 3, "title": "Fit and Predict",
     "sub": "How the best line is found, and what it predicts",
     "icon": "fit-predict"},
    {"id": 4, "title": "Evaluate and Detect",
     "sub": "Measure the misses, then turn them into an alarm",
     "icon": "metrics-gauge"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────
# Multiple-choice questions covering the lesson's key concepts. Each entry:
#   q          : the question
#   options    : list of choices
#   answer     : 0-based index of the correct choice
#   explanation: shown after the user reveals or answers the question
#
# The quiz is rendered by the shared portal/templates/quiz.html template via
# the /quiz route below. State is persisted to localStorage per-lesson so
# learners can come back, see what they got right, and retake.

QUIZ = [
    {
        "q": "Which of these questions needs regression?",
        "options": [
            "How many gigabytes will leave this host tonight?",
            "Is this email phishing?",
            "Which malware family does this file belong to?",
            "Should the gateway allow this connection?",
        ],
        "answer": 0,
        "explanation": "The answer is a number, and it matters how far off you are. The other three ask for a label, which is <strong>classification</strong>, even if there are more than two labels to choose from.",
    },
    {
        "q": "After training, what does this lesson's model consist of?",
        "options": [
            "The 400 training rows",
            "The formula that searches for the best line",
            "Two numbers: the slope and the intercept",
            "The Python script",
        ],
        "answer": 2,
        "explanation": "Training finds the slope (1.82) and the intercept (28.07), and these two numbers <em>are</em> the model. The formula that finds them is the algorithm. The training rows are no longer needed for a prediction.",
    },
    {
        "q": "Model A has an error of 0 ms on the training rows and 22 ms on the test rows. Model B has 15 ms on both. Which one do you use?",
        "options": [
            "Model A, because its training error is perfect",
            "Model B, because it does better on rows it has never seen",
            "Either one, because their averages are similar",
            "Neither, because a good model has no error",
        ],
        "answer": 1,
        "explanation": "In production every row is new, so only the test error counts. The gap of model A is the sign of <strong>overfitting</strong>: it has memorised its training rows, noise included.",
    },
    {
        "q": "The slope is 1.82 ms per request. The load rises from 60 to 80 requests per second. What does the model predict?",
        "options": [
            "The response time doubles",
            "The response time rises by 1.82 ms",
            "The response time rises by 28 ms",
            "The response time rises by about 36 ms",
        ],
        "answer": 3,
        "explanation": "20 more requests at 1.82 ms each make 36.4 ms. The intercept of 28 ms is the base for a server without traffic. It is part of both predictions, so it does not change the difference.",
    },
    {
        "q": "Your response-time model reports an RMSE of 15 ms. What does that tell you?",
        "options": [
            "15% of the predictions are wrong",
            "A prediction is typically off by about 15 ms",
            "No prediction is off by more than 15 ms",
            "The model explains 15% of the variation",
        ],
        "answer": 1,
        "explanation": "RMSE is a typical miss in the unit of the target. It is not a maximum: in the lab the RMSE is 15.3 ms, and the largest positive miss is 39.2 ms.",
    },
    {
        "q": "You lower the alarm line from 3σ to 2σ above the prediction. What happens?",
        "options": [
            "Fewer alarms, and fewer attacks caught",
            "The model becomes more accurate",
            "More attacks caught, and more false alarms",
            "More attacks caught, and fewer false alarms",
        ],
        "answer": 2,
        "explanation": "In the lab the detector then catches 42 of 50 attacks instead of 34, and flags 3 of 100 normal measurements instead of 0. The model itself does not change. You only choose another compromise between missed attacks and false alarms.",
    },
]


CHALLENGES = {
    0: {
        "q": "The lab data stops at 200 requests per second. A colleague fits the line and reads off the response time at 2,000. Would you trust the answer?",
        "a": "No. The line answers about <strong>3.7 seconds</strong>, but nothing in the data supports that. A real server slows down evenly only up to a point. Then its queues fill, and response times shoot up or requests fail. A line describes the range you measured, so collect data at high load before you predict there.",
    },
    1: {
        "q": "The best line on this data still has an error of 15.1 ms. Why can no straight line get to zero? And would a model that does reach zero on these 500 rows be better?",
        "a": "The measurements contain <strong>random noise</strong> of about 15 ms, and a straight line cannot follow it. A model with many more numbers could pass through every single point and reach zero. But it would have learned the noise of these 500 rows, and the noise of tomorrow's rows is different. So a perfect error on known rows is a warning sign. The next step shows how to catch it.",
    },
    2: {
        "q": "A vendor shows you a malware detector with 99.9% accuracy. Which two questions about the test data do you ask first, and why?",
        "a": "<strong>Did the model see any of the test samples during training?</strong> Near copies count too: malware families come in many almost identical files. <strong>Were the test samples newer than the training samples?</strong> In production the detector always meets files from the future. If old and new samples were shuffled, the test was easier than real life. A good answer names the date of the split.",
    },
    3: {
        "q": "The slope is 1.82 ms per request and the intercept is 28 ms. The customer replaces the server's processor with one that is twice as fast. What do you expect to happen to the two numbers, and what does that mean for the baseline?",
        "a": "The <strong>slope</strong> should fall, because each request needs less work. The <strong>intercept</strong> may fall a little, but part of it does not depend on the processor, for example the network. The old baseline no longer fits: it expects slow answers, so an attack on the faster server could stay below the alarm line. After every change to the system, the baseline has to be <strong>trained again</strong>.",
    },
    4: {
        "q": "A team can look at 10 alarms a day from this detector, at one measurement a minute. Use the slider in Explore: what is the lowest k that fits, and how many of the 50 attacks does it catch?",
        "a": "About <strong>k = 2.5</strong>. It gives roughly 9 false alarms a day and catches 39 of 50 attacks. At k = 2 the team would get about 33 false alarms a day for three more attacks. At k = 3 it would get only 2 a day, but the detector would catch 34. The right value depends on the time of the team, not only on the mathematics.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage1_classic_ml/02_linear_regression"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_understanding_regression/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_understanding_regression/handson.md"),
        ("solution", "Solution", f"{_base}/1_understanding_regression/solution_understanding_regression.py")],
    1: [("lecture", "Lecture", f"{_base}/0_interactive_intro/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/0_interactive_intro/handson.md"),
        ("solution", "Explore Script", f"{_base}/0_interactive_intro/explore_model_knobs.py")],
    2: [("lecture", "Lecture", f"{_base}/2_train_test_split/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_train_test_split/handson.md"),
        ("solution", "Solution", f"{_base}/2_train_test_split/solution_train_test_split.py")],
    3: [("lecture", "Lecture", f"{_base}/3_fit_and_predict/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_fit_and_predict/handson.md"),
        ("solution", "Solution", f"{_base}/3_fit_and_predict/solution_fit_and_predict.py")],
    4: [("lecture", "Lecture", f"{_base}/4_evaluate_regression/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_evaluate_regression/handson.md"),
        ("solution", "Solution", f"{_base}/4_evaluate_regression/solution_evaluate_regression.py")],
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
    return render_template("s1_02/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s1_02/step_{n:02d}.html", **base_ctx(n))


@bp.route("/quiz")
def quiz():
    return render_template(
        "quiz.html",
        steps=STEPS,
        current=len(STEPS) - 1,  # keep last step "complete" in progress bar
        lesson_id=LESSON_ID,
        lesson_title=LESSON_TITLE,
        url_prefix=f"/lesson/{LESSON_ID}",
        quiz=QUIZ,
        quiz_count=len(QUIZ),
        is_quiz=True,
    )
