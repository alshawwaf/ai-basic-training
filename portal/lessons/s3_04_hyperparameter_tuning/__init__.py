"""
Lesson 3.4 — Hyperparameter Tuning
Flask Blueprint for the hyperparameter exploration workshop.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s3_04",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s3_04"
LESSON_TITLE = "Hyperparameters & Tuning"

STEPS = [
    {"id": 0, "title": "What Are Hyperparameters?",     "sub": "Parameters vs hyperparameters",            "icon": "dial-tuning"},
    {"id": 1, "title": "Learning Rate Sensitivity",     "sub": "The most important knob to turn",          "icon": "learning-rate"},
    {"id": 2, "title": "Batch Size Effects",            "sub": "Many rough corrections or few exact ones", "icon": "batch-stack"},
    {"id": 3, "title": "Architecture Search",           "sub": "Systematic search over width and depth",   "icon": "arch-search"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "Which of these numbers does training change by itself?",
        "options": [
            "The learning rate",
            "The number of units in a layer",
            "The weights and biases",
            "The batch size",
        ],
        "answer": 2,
        "explanation": "Weights and biases are the <strong>parameters</strong>: training corrects them after every batch. The other three are <strong>hyperparameters</strong>. You set them before the run, and they only change when you start a new one.",
    },
    {
        "q": "You train with a learning rate of 0.1. The loss jumps up and down and ends higher than it began. What do you try next?",
        "options": [
            "A learning rate of 0.01, then 0.001",
            "A learning rate of 1",
            "The same rate with ten times as many epochs",
            "A network with more layers",
        ],
        "answer": 0,
        "explanation": "Jumping means that the steps are too large, so go down in factors of ten. More epochs do not help: the weights keep jumping across the valley. In the lab, 0.1 ends at 63% validation accuracy and 0.001 at 90%.",
    },
    {
        "q": "In the lab, a batch size of 32 reaches 0.90 after 30 epochs and the full batch only 0.73. What is the main reason?",
        "options": [
            "The full batch uses fewer rows in each epoch",
            "The gradient of the full batch is less exact",
            "The full batch needs a different loss function",
            "The full batch made 30 corrections, the small one 1,500",
        ],
        "answer": 3,
        "explanation": "Both read all 1,600 rows in every epoch, and the full batch even gets the more exact gradient. But it corrects the weights once per epoch and not 50 times. With 1,500 corrections it reaches 0.87.",
    },
    {
        "q": "One network scores 0.8900 with 35,841 parameters, another 0.8825 with 5,569. Both were scored on the same 400 rows. Which one do you put on a gateway?",
        "options": [
            "The large one, because the higher score always wins",
            "The small one: the gap is 3 of 400 rows, and it costs less to run",
            "Neither, because both scores are below 0.90",
            "The large one, because more parameters are safer",
        ],
        "answer": 1,
        "explanation": "Three rows are within the noise; another seed or another data set can turn the order around. The small network needs less memory and answers faster, on every connection it checks.",
    },
    {
        "q": "You want to tune four settings, and a grid would need 81 runs of two minutes each. Why is a random search with 20 runs often good enough?",
        "options": [
            "It tries a new value of every setting in each run, so the settings that matter are covered better",
            "It always finds the best combination",
            "Each random run trains faster than a grid run",
            "It needs no validation data",
        ],
        "answer": 0,
        "explanation": "The grid tests only three values of each setting, however many runs you pay for. Usually one or two settings matter most, and 20 random runs try 20 values of them. That takes 40 minutes and not 162. It gives no guarantee of finding the very best combination.",
    },
    {
        "q": "The recall of a detector falls from 92% to 78% after a retraining. Which record helps you most to find the cause?",
        "options": [
            "The number of parameters of the network",
            "The accuracy on the training data",
            "The settings, the seed and the data version of both runs",
            "The time each training took",
        ],
        "answer": 2,
        "explanation": "The first question is what changed. With settings, seed and data version of both runs you can compare them, repeat the old run and go back to it. Keep this record under version control, next to the model.",
    },
]


CHALLENGES = {
    0: {
        "q": "A colleague shows you a new detector: 'I changed the dropout rate, and accuracy went up from 0.930 to 0.938.' There was one run of each version. What do you ask before you believe it?",
        "a": "Ask <strong>how large the noise is</strong>. In the lab, the same network with the same settings scored 0.9375 and 0.9275 in two runs, a gap of 0.010. A gain of 0.008 can be luck. Ask for several runs of each version with different seeds, scored on the same rows, and compare the averages. Also ask whether dropout was the only setting that changed, and whether the settings and seeds are written down.",
    },
    1: {
        "q": "A detector is retrained every night without anybody watching. One morning it misses most attacks, but the job reported success. How can a learning rate cause this, and which check would have stopped it?",
        "a": "A wrong learning rate raises no error. If the new data no longer suits the old rate, the loss <strong>hardly moves</strong> or <strong>jumps up and down</strong>, and the job still saves a model. Put a gate before the release: score the new model and the one in production on the same validation rows, look at recall, and keep the old model if the new one is worse. Store the loss curve too. It tells you whether to raise or to lower the rate.",
    },
    2: {
        "q": "You train a phishing detector on 10,000 mails, of which 1% are phishing. Compare a batch size of 32 with 1,024: how many corrections does each make per epoch, and what does each mean for the rare phishing mails?",
        "a": "Batch size 32 makes <strong>313 corrections</strong> per epoch, 1,024 makes only <strong>10</strong>. So the large batch needs many more epochs to learn as much. But 72% of the small batches contain no phishing mail at all, while a batch of 1,024 has about ten. A sensible start is 64 to 256 together with a higher weight for the phishing class (<code>class_weight</code>). Judge the result by recall, because a model that lets everything through is already 99% accurate.",
    },
    3: {
        "q": "A vendor says: 'We tested 500 network designs, and the best one reaches 99.2% on our validation data.' Which two questions do you ask?",
        "a": "First: <strong>was the 99.2% measured on data that played no part in the search?</strong> With 500 candidates, one of them also wins by luck on exactly these rows, so its score is a little too good. A fair number comes from a third set that was used once. Second: <strong>how large is it, and how good was the smallest design that came close?</strong> In the lab, a network with a sixth of the parameters was only 3 of 400 rows behind. On a gateway, that is the better deal.",
    },
}

_base = "curriculum/stage3_neural_networks/04_hyperparameter_tuning"

MATERIALS = {
    0: [("lecture", "What Are Hyperparameters?", f"{_base}/1_what_are_hyperparameters/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_what_are_hyperparameters/handson.md"),
        ("solution", "Solution", f"{_base}/1_what_are_hyperparameters/solution_what_are_hyperparameters.py")],
    1: [("lecture", "Learning Rate Sensitivity", f"{_base}/2_learning_rate_sensitivity/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_learning_rate_sensitivity/handson.md"),
        ("solution", "Solution", f"{_base}/2_learning_rate_sensitivity/solution_learning_rate_sensitivity.py")],
    2: [("lecture", "Batch Size Effects", f"{_base}/3_batch_size_effects/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_batch_size_effects/handson.md"),
        ("solution", "Solution", f"{_base}/3_batch_size_effects/solution_batch_size_effects.py")],
    3: [("lecture", "Architecture Search", f"{_base}/4_architecture_search/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_architecture_search/handson.md"),
        ("solution", "Solution", f"{_base}/4_architecture_search/solution_architecture_search.py")],
}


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


@bp.route("/")
def index():
    return render_template("s3_04/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s3_04/step_{n:02d}.html", **base_ctx(n))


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
