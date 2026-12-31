"""
Lesson 3.1: First Neural Network in Keras.
The pages show recorded results of the lab (lab_run.py) and small models that run in the browser.
"""

from flask import Blueprint, render_template

from .lab_run import RUNS, TEST

bp = Blueprint(
    "s3_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s3_01"
LESSON_TITLE = "First Neural Network in Keras"

# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "What is a Neuron?",    "sub": "A weighted sum and one fixed rule",         "icon": "neuron"},
    {"id": 1, "title": "Activation Functions",  "sub": "ReLU, sigmoid, and softmax",               "icon": "activation-curve"},
    {"id": 2, "title": "Build a Network",       "sub": "Layers, widths, and parameter counts",     "icon": "network-layers"},
    {"id": 3, "title": "The Forward Pass",      "sub": "From measurements to a decision",          "icon": "forward-pass"},
    {"id": 4, "title": "The Training Loop",     "sub": "Epochs, batches, and loss curves",         "icon": "training-loop"},
    {"id": 5, "title": "Overfitting",           "sub": "When more training makes it worse",        "icon": "overfit-curve"},
    {"id": 6, "title": "Neural Net vs Baseline", "sub": "Does the network earn its place?",        "icon": "vs-compare"},
    {"id": 7, "title": "When to Go Deep",       "sub": "The right tool for the data",              "icon": "depth-stack"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A neuron has the weights 1.5 and -1.0, a bias of -0.5 and ReLU. The inputs are 2.0 and 1.0. What comes out?",
        "options": [
            "0, because one weight is negative",
            "2.5",
            "1.5",
            "A probability between 0 and 1",
        ],
        "answer": 2,
        "explanation": "2.0 &times; 1.5 - 1.0 &times; 1.0 - 0.5 = <strong>1.5</strong>. The sum is positive, so ReLU passes it through unchanged. Only sigmoid or softmax would turn it into a share between 0 and 1.",
    },
    {
        "q": "Somebody removes the activation functions from both hidden layers of your network and trains it again. What is it now?",
        "options": [
            "As limited as logistic regression, whatever its number of layers",
            "The same network, but faster",
            "A network that needs more epochs to reach the same result",
            "A network that can only answer yes or no",
        ],
        "answer": 0,
        "explanation": "A weighted sum of weighted sums is again a weighted sum, so the layers collapse into one straight rule. In our test the AUC fell from 0.910 to 0.835, next to 0.831 for logistic regression.",
    },
    {
        "q": "How many parameters does <code>Dense(32)</code> have when it reads 10 inputs?",
        "options": [
            "42",
            "320",
            "330",
            "352",
        ],
        "answer": 3,
        "explanation": "One weight for each pair of input and neuron, plus one bias for each neuron: 10 &times; 32 + 32 = <strong>352</strong>. If you answered 320, you forgot the biases.",
    },
    {
        "q": "What does backpropagation deliver in every turn of the training loop?",
        "options": [
            "New training data for the next batch",
            "The gradient: for each weight, which way it should move and how strongly",
            "The learning rate for the next epoch",
            "The final accuracy on the test set",
        ],
        "answer": 1,
        "explanation": "Backpropagation goes from the loss back to the input and computes one number for each weight. The optimiser then moves every weight a small step. The learning rate sets the size of these steps, and you choose it.",
    },
    {
        "q": "After epoch 8 the validation loss rises. The validation accuracy stays flat and the training loss keeps falling. What do you conclude?",
        "options": [
            "Overfitting has begun: keep the weights from around epoch 8",
            "All is well, because the accuracy has not dropped",
            "The network is too small, so add layers",
            "The learning rate is too low",
        ],
        "answer": 0,
        "explanation": "The network makes about as many mistakes as before, but with more confidence. The loss shows this first, because it also asks how sure the model was. Accuracy only counts which side of 0.5 a prediction falls on.",
    },
    {
        "q": "On your log table the network reaches an AUC of 0.905 and logistic regression 0.903. Both were tested on 48 attacks. Which one do you deploy?",
        "options": [
            "The network, because it has the higher AUC",
            "Neither, before a third hidden layer has been tried",
            "Logistic regression: the gap is noise, and it is easier to explain and to run",
            "The network, because it has more parameters",
        ],
        "answer": 2,
        "explanation": "With 48 attacks, a gap of 0.002 can turn around on the next sample. When two models are level, take the simpler one. The network has to win by a margin that holds on several samples and changes what the analyst sees.",
    },
]


CHALLENGES = {
    0: {
        "q": "In Explore, set all three weights to 0 and move the input values. What does the neuron answer? Why must a new layer not start this way?",
        "a": "It always gives the same answer, <strong>activation(bias)</strong>, whatever the connection looks like. In a layer it gets worse. Neurons that start with identical weights compute the same output and receive the same correction, so they stay copies of each other. Eight neurons then do the work of one. That is why weights start at <strong>small random values</strong>.",
    },
    1: {
        "q": "A detector must flag a printer that suddenly sends a lot and a server that suddenly falls silent. Why does logistic regression fail at this, and why do more layers without an activation function not help?",
        "a": "Both alarms depend on two inputs together: today's traffic <strong>compared with</strong> the usual traffic of the device. Logistic regression draws one straight line and can cut off one side only. Layers without an activation function collapse into one weighted sum, so they draw one straight line too. With ReLU, some neurons react to 'too much' and others to 'too little', and the next layer combines them.",
    },
    2: {
        "q": "A network reads 10 inputs and has layers of 256, 128, 64 and 1 neurons, 44,033 parameters in all. How many of them are in the first layer? What do you worry about with 1,280 training rows?",
        "a": "The first layer has 10 &times; 256 + 256 = <strong>2,816</strong>. Most of the rest, 32,896, sits between the first two hidden layers. That makes 34 parameters for each training row, enough to <strong>memorise every row</strong>, including the wrongly labelled ones. Start with 16 to 64 neurons, watch the result on unseen data, and grow only if the network is weak on its training data too.",
    },
    3: {
        "q": "In Explore, draw new random weights several times for the same connection. The answers differ, and each looks like a proper probability. How would you find out whether a network somebody hands you has been trained at all?",
        "a": "You cannot tell from a single output: random weights also give a neat number between 0 and 1. Send in <strong>connections whose answer you know</strong> and compare. A trained network ranks real attacks above normal traffic, so its AUC is well above 0.5. A random one lands near 0.5. The right shape of the output only proves that the wiring is correct.",
    },
    4: {
        "q": "A colleague watches the training and sees the loss of single batches jump up now and then. He wants to stop the run. What do you tell him, and what would make you agree?",
        "a": "A batch holds only 32 rows, so one with several hard cases gives a higher loss. That is normal as long as the <strong>average over each epoch falls</strong>. Agree with him if the epoch average itself rises or jumps up and down. Then the learning rate is often too high, so each correction overshoots. Lower it, for example from 0.01 to 0.001, and start again.",
    },
    5: {
        "q": "A malware detector was trained for 60 epochs. The training loss fell to the end, and the validation loss was lowest at epoch 12. Which weights do you ship, and what do you expect from the weights of epoch 60?",
        "a": "Ship the weights of <strong>epoch 12</strong>. From then on the network learned details of its training files that new files do not share. The weights of epoch 60 look better on known samples. They would probably miss more <strong>new variants</strong>, or raise false alarms with high confidence. In Keras, early stopping does this for you and can restore the best weights. Confirm the choice on test files that are newer than the training files.",
    },
    6: {
        "q": "In Explore, switch to 'Same false alarms' and accept 9. How many attacks does each model find? Your customer can handle only 9 false alarms: which model do you recommend, and what do you check first?",
        "a": "The network finds 34 of 48 attacks and logistic regression 22, at the same workload. Here the network earns its place. Before you recommend it, check that the lead holds on <strong>newer data</strong>, because 48 attacks are a small sample. Then ask whether the analysts need a reason for each alert. If the lead shrinks to one or two attacks, take the simpler model.",
    },
    7: {
        "q": "Your team has 500 labelled malware files and 50,000 clean ones, with 40 features computed for each file. Would you start with a neural network?",
        "a": "No. The features exist already, and 500 examples of malware are few for a network with thousands of parameters. Start with <strong>a random forest or boosted trees</strong> and a higher weight for the malware class. Judge them by the malware found at a fixed number of false alarms, because calling everything clean is already 99% accurate. Think about a network when the trees stop improving, or when you want to read the raw files with a pretrained model.",
    },
}


# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage3_neural_networks/01_first_neural_network"

MATERIALS = {
    0: [("lecture", "What is a Neuron?", f"{_base}/1_from_numpy_to_keras/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_from_numpy_to_keras/handson.md"),
        ("solution", "Solution", f"{_base}/1_from_numpy_to_keras/solution_from_numpy_to_keras.py")],
    1: [("lecture", "Activation Functions", f"{_base}/1b_activation_functions/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1b_activation_functions/handson.md"),
        ("solution", "Solution", f"{_base}/1_from_numpy_to_keras/solution_from_numpy_to_keras.py")],
    2: [("lecture", "Build a Network", f"{_base}/2_build_the_network/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_build_the_network/handson.md"),
        ("solution", "Solution", f"{_base}/2_build_the_network/solution_build_the_network.py")],
    3: [("lecture", "The Forward Pass", f"{_base}/2b_forward_pass/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2b_forward_pass/handson.md"),
        ("solution", "Solution", f"{_base}/2_build_the_network/solution_build_the_network.py")],
    4: [("lecture", "The Training Loop", f"{_base}/3_compile_and_train/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_compile_and_train/handson.md"),
        ("solution", "Solution", f"{_base}/3_compile_and_train/solution_compile_and_train.py")],
    5: [("lecture", "Overfitting", f"{_base}/3b_overfitting/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3b_overfitting/handson.md"),
        ("solution", "Solution", f"{_base}/3_compile_and_train/solution_compile_and_train.py")],
    6: [("lecture", "Neural Net vs Baseline", f"{_base}/4_evaluate_and_improve/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_evaluate_and_improve/handson.md"),
        ("solution", "Solution", f"{_base}/4_evaluate_and_improve/solution_evaluate_and_improve.py")],
    7: [("lecture", "When to Go Deep", f"{_base}/5_when_to_go_deep/lecture.md")],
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


# ── Routes ────────────────────────────────────────────────────────────────

@bp.route("/")
def index():
    return render_template("s3_01/index.html",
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

    if n == 4:
        ctx["training"] = {k: RUNS["64-32"][k][:20] for k in ("loss", "accuracy")}   # the lab stops at 20 epochs
    elif n == 5:
        ctx["runs"] = RUNS
    elif n == 6:
        ctx["test"] = TEST

    return render_template(f"s3_01/step_{n:02d}.html", **ctx)
