"""
Lesson 1.4: Decision Trees
Flask Blueprint for the network traffic classification workshop.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s1_04",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s1_04"
LESSON_TITLE = "Decision Trees"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "How Trees Make Decisions",
     "sub": "How a tree chooses the questions it asks",
     "icon": "tree-branches"},
    {"id": 1, "title": "Train and Read the Tree",
     "sub": "Follow a connection from the first question to the verdict",
     "icon": "tree-train"},
    {"id": 2, "title": "Feature Importance",
     "sub": "Which features the tree relies on, and which it can lose",
     "icon": "bar-ranked"},
    {"id": 3, "title": "Depth and Overfitting",
     "sub": "Where learning ends and memorising begins",
     "icon": "tree-depth"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "What does a decision tree learn during training?",
        "options": [
            "A weight for each feature, as in logistic regression",
            "Which questions to ask, in which order, and where to cut",
            "The average connection of each class",
            "Nothing: an analyst enters the limits",
        ],
        "answer": 1,
        "explanation": "A trained tree is a flowchart of yes or no questions, such as <em>connection_rate &le; 49.37?</em> The features, the order and the limits all come from the labelled data. No weights are involved, which is why you can read the result.",
    },
    {
        "q": "A group holds 50 benign and 50 DoS connections. One cut puts all benign on one side and all DoS on the other. What is the gain?",
        "options": [
            "0.0",
            "0.25",
            "0.5",
            "1.0",
        ],
        "answer": 2,
        "explanation": "Before the cut, Gini is 1 &minus; (0.5&sup2; + 0.5&sup2;) = <strong>0.5</strong>. Afterwards both sides are pure, so their Gini is 0. The gain is the drop, 0.5. No cut of this group can do better.",
    },
    {
        "q": "One leaf of a tree says port_scan, but only 3 training connections ended there. How far do you trust it?",
        "options": [
            "Fully, because the leaf is pure",
            "Not at all, because leaves never give a verdict",
            "Little: three rows can be chance, so test it on more traffic",
            "Fully, if the tree is deep enough",
        ],
        "answer": 2,
        "explanation": "A leaf with three rows can be pure by accident, or rest on a wrong label. In the lab's tree, one leaf holds 305 connections and another holds 1. Always read the number of samples together with the class.",
    },
    {
        "q": "In the lab, failed_connections has an importance of 0.000. What does that tell you?",
        "options": [
            "This tree never used it; another feature had already done its work",
            "It is the same for all four kinds of traffic",
            "The column is empty or broken",
            "No model could ever use it",
        ],
        "answer": 0,
        "explanation": "Port scans average 4.0 failed connections and benign traffic 1.1, so the feature does carry a signal. The tree asked about the destination ports first, and then failed connections had nothing to add. Importance describes one tree, not the value of a field.",
    },
    {
        "q": "A tree gets 100% of the training connections right and 78% of new ones. What happened?",
        "options": [
            "It is too simple and needs more depth",
            "The test data is broken",
            "This is normal and harmless",
            "It memorised the training data, including chance and wrong labels",
        ],
        "answer": 3,
        "explanation": "A large gap between the two scores is the sign of <strong>overfitting</strong>. Without a limit the lab's tree does exactly this, with 240 leaves for 1,600 connections. A lower <code>max_depth</code> or a higher <code>min_samples_leaf</code> holds it back.",
    },
    {
        "q": "Four trees, scores on training and on new data. Which one do you choose?",
        "options": [
            "Depth 1: 47% and 48%",
            "Depth 6: 88% and 88%",
            "Depth 10: 93% and 86%",
            "Depth 15: 98% and 81%",
        ],
        "answer": 1,
        "explanation": "The score on new data decides, and depth 6 has the best one. Depth 1 also has a tiny gap, but it is wrong half of the time. Depth 10 and 15 look better only on data they already know.",
    },
]


# ── Reflect ─────────────────────────────────────────────────────────────────

CHALLENGES = {
    0: {
        "q": "A group holds 60 benign and 40 DoS connections. Cut A gives two groups of 50, each with 30 benign and 20 DoS. Cut B gives one group with 58 benign and 2 DoS, and one with 2 benign and 38 DoS. Which cut does the tree choose, and what is the gain of cut A?",
        "a": "It chooses <strong>cut B</strong>. Cut A has a gain of <strong>zero</strong>: both halves have the same mix as before, 60% to 40%, so their Gini is still 0.48. The groups got smaller but not purer. Cut B brings the average down from 0.48 to 0.077, a gain of 0.403. The tree does not care how evenly a question divides the traffic. It cares how unmixed the two sides are.",
    },
    1: {
        "q": "A connection with 60 connections per second, 14 destination ports and a duration of 5 seconds raises an alert. Follow it through the lab's tree in Explore. Then write the reason in one sentence for a colleague who has never heard of decision trees.",
        "a": "The path is <em>connection_rate above 49.37, unique_dest_ports above 10</em>, and the verdict is <strong>port_scan</strong>. For example: <em>\"This source opened 60 connections per second and tried 14 different ports; normal users touch about four.\"</em> One thing to add for the careful colleague: only 6 training connections ever reached this leaf. The verdict makes sense, but it rests on little evidence.",
    },
    2: {
        "q": "A customer can send only three of the six fields. Would you take the three with the highest importance? And why would you hesitate to build the detector on a single field, even if it scored well?",
        "a": "The top three (rate, ports, bytes) are a good start: 85.3% against 85.8% with all six. But the ranking comes from one tree that had all six fields. Among all sets of three, <strong>ports, bytes and duration</strong> does slightly better, with 85.5%. That is one connection in 400, so treat both as equal and let the cost decide. A single field is risky for another reason: an attacker who controls that one value, for example by scanning more slowly, passes unseen.",
    },
    3: {
        "q": "A vendor shows you a detector with 99.8% accuracy on 50,000 samples from its own collection. Which two questions do you ask before you believe the number?",
        "a": "First: <strong>were these samples used for training?</strong> In the lab, a tree without a depth limit scores 100% on the data it learned from and 78.5% on new traffic. Second: <strong>how does it score on newer traffic, or on ours?</strong> A test on fresh data shows whether the model learned patterns or details. A trial in the customer's own network, with false alarms counted, answers both questions at once.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage1_classic_ml/04_decision_trees"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_how_trees_make_decisions/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_how_trees_make_decisions/handson.md"),
        ("solution", "Solution", f"{_base}/1_how_trees_make_decisions/solution_how_trees_make_decisions.py")],
    1: [("lecture", "Lecture", f"{_base}/2_train_and_read_the_tree/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_train_and_read_the_tree/handson.md"),
        ("solution", "Solution", f"{_base}/2_train_and_read_the_tree/solution_train_and_read_the_tree.py")],
    2: [("lecture", "Lecture", f"{_base}/3_feature_importance/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_feature_importance/handson.md"),
        ("solution", "Solution", f"{_base}/3_feature_importance/solution_feature_importance.py")],
    3: [("lecture", "Lecture", f"{_base}/4_depth_and_overfitting/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_depth_and_overfitting/handson.md"),
        ("solution", "Solution", f"{_base}/4_depth_and_overfitting/solution_depth_and_overfitting.py")],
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
    return render_template("s1_04/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s1_04/step_{n:02d}.html", **base_ctx(n))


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
