"""
Lesson 3.2 — Dropout & Regularisation
Flask Blueprint for the dropout, batch normalisation, and early stopping workshop.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s3_02",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s3_02"
LESSON_TITLE = "Deeper Networks & Dropout"

STEPS = [
    {"id": 0, "title": "Demonstrate Overfitting",  "sub": "Watch an oversized network learn by heart",    "icon": "overfit-curve"},
    {"id": 1, "title": "Add Dropout",              "sub": "Silence random neurons during training",       "icon": "dropout-x"},
    {"id": 2, "title": "Batch Normalisation",      "sub": "Keep the numbers between layers on one scale",  "icon": "batchnorm"},
    {"id": 3, "title": "Early Stopping",           "sub": "End training at the right moment",             "icon": "early-stop"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A network with 134,657 parameters learns from 1,280 rows. After 50 epochs it gets <strong>100%</strong> of the training rows right, including those with a random label. What does that tell you?",
        "options": [
            "The network found a rule that explains every row",
            "The network has learned rows by heart, including the noise",
            "The network needs more epochs to settle",
            "The validation rows were easier than the training rows",
        ],
        "answer": 1,
        "explanation": "No rule explains a random label, so the only way to get those rows right is to memorise them. With about 105 parameters for each row there is room for that. A perfect training score on noisy data is a warning, not a success.",
    },
    {
        "q": "During training, the validation loss rises for 20 epochs while the validation accuracy stays at 93%. What is happening?",
        "options": [
            "Nothing: only the accuracy counts",
            "The validation set is too large",
            "The learning rate is too small",
            "The network makes about as many mistakes, but with growing confidence",
        ],
        "answer": 3,
        "explanation": "Accuracy counts only the side of the threshold. The loss also punishes a wrong answer more the surer the network is. In the lab the large network gave 10 of its 13 missed attacks a score below 1%, so a lower alert threshold hardly helps any more.",
    },
    {
        "q": "What does <code>Dropout(0.3)</code> do while the network trains?",
        "options": [
            "For every sample it sets each neuron of the layer to zero with a chance of 30%",
            "It deletes the 30% of the neurons with the smallest weights",
            "It leaves out 30% of the training rows",
            "It lowers the learning rate by 30%",
        ],
        "answer": 0,
        "explanation": "The selection is random and new for every sample. The neurons that stay on are scaled up to keep the level. Because no neuron can count on its neighbours, each one has to learn something that is useful on its own.",
    },
    {
        "q": "You send the same event five times to a model that was trained with dropout, and you get five different scores. What is the most likely cause?",
        "options": [
            "This is normal for a network with dropout",
            "The dropout rate was too low",
            "Dropout is still switched on in the serving code",
            "The model was trained for too few epochs",
        ],
        "answer": 2,
        "explanation": "Dropout belongs to training only. In prediction all neurons work and the answer is always the same. Keras takes care of this in <code>predict</code>. In other serving code somebody has to switch it off, and five equal events are a quick test.",
    },
    {
        "q": "A colleague adds BatchNorm to an overfitting network and expects the overfitting to stop. What did the lab show?",
        "options": [
            "He is right: BatchNorm replaces dropout",
            "Training became faster and steadier, but the validation loss still climbed",
            "BatchNorm made no difference to training at all",
            "BatchNorm works only together with early stopping",
        ],
        "answer": 1,
        "explanation": "With BatchNorm the training loss rose in 4 epochs instead of 12. The network still reached 100% on the training rows, and its validation loss ended at 0.565, about twice its best value. BatchNorm helps training. Dropout and early stopping work against overfitting.",
    },
    {
        "q": "Training runs with <code>patience=5</code> and <code>restore_best_weights=True</code>. The best validation loss was at epoch 25. When does training stop, and which weights does the model keep?",
        "options": [
            "It stops at epoch 25 and keeps epoch 25",
            "It stops at epoch 30 and keeps epoch 30",
            "It stops at epoch 30 and keeps the average of epochs 25 to 30",
            "It stops at epoch 30 and keeps epoch 25",
        ],
        "answer": 3,
        "explanation": "The callback needs five epochs without a new best value to be sure, so it stops at epoch 30. Then it puts the weights of epoch 25 back. Without <code>restore_best_weights=True</code> you would ship epoch 30, which is worse.",
    },
]


CHALLENGES = {
    0: {
        "q": "A vendor shows you a detector with 100% on its training data and 93% on validation data, and suggests a network with more layers to close the gap. What do you answer?",
        "a": "<strong>More layers will not close the gap.</strong> 100% on the training data means the network already has room to memorise; more layers add more room. In the lab, going from three to five layers left the accuracy gap as it was and raised the validation loss from 0.78 to 1.27. Ask for the <strong>loss curves</strong> and the epoch with the lowest validation loss, and suggest less capacity, dropout, early stopping or more data.",
    },
    1: {
        "q": "In the lab, the dropout rate 0.5 gave a lower validation loss than 0.3. Would you set 0.5 as the standard for every model of your team?",
        "a": "<strong>No.</strong> 0.5 won because the network was far too large for 1,280 rows and had neurons to spare. A small network can lose too much capacity at the same rate. You would see that in a poor <strong>training</strong> accuracy: the model then learns too little, not too much. Start at 0.2 to 0.3, compare the validation loss, and raise the rate if the network still overfits.",
    },
    2: {
        "q": "A model with BatchNorm has run well for a year. Then the company moves to a new proxy, and transfers look three times as large to the sensor. Why can the scores change although nobody touched the model?",
        "a": "In prediction BatchNorm does not measure the live traffic. It uses the <strong>mean and spread stored during training</strong>, and those describe the old traffic. The new values land in another range, and so does everything after them. The scaler in front of the network has the same problem. Compare the <strong>score distribution</strong> before and after the change, and retrain with new data when it has moved.",
    },
    3: {
        "q": "A nightly job retrains your phishing model for a fixed 100 epochs. You may change one line. What do you change, and which number do you write to the log every night?",
        "a": "Add <strong>EarlyStopping</strong> on the validation loss with a patience of 5 to 10 and <code>restore_best_weights=True</code>. The 100 epochs become an upper limit. Log the <strong>best epoch</strong> and its validation loss. If the best epoch jumps from 12 to 1, or the loss doubles overnight, look at the new training data before the model goes live.",
    },
}

_base = "curriculum/stage3_neural_networks/02_dropout_regularisation"

MATERIALS = {
    0: [("lecture", "Demonstrate Overfitting", f"{_base}/1_demonstrate_overfitting/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_demonstrate_overfitting/handson.md"),
        ("solution", "Solution", f"{_base}/1_demonstrate_overfitting/solution_demonstrate_overfitting.py")],
    1: [("lecture", "Add Dropout", f"{_base}/2_add_dropout/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_add_dropout/handson.md"),
        ("solution", "Solution", f"{_base}/2_add_dropout/solution_add_dropout.py")],
    2: [("lecture", "Batch Normalisation", f"{_base}/3_batch_normalisation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_batch_normalisation/handson.md"),
        ("solution", "Solution", f"{_base}/3_batch_normalisation/solution_batch_normalisation.py")],
    3: [("lecture", "Early Stopping", f"{_base}/4_early_stopping/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_early_stopping/handson.md"),
        ("solution", "Solution", f"{_base}/4_early_stopping/solution_early_stopping.py")],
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
    return render_template("s3_02/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s3_02/step_{n:02d}.html", **base_ctx(n))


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
