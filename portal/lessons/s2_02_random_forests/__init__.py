"""
Lesson 2.2 — Random Forests
Flask Blueprint: sort malware from benign files with a random forest.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s2_02",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s2_02"
LESSON_TITLE = "Random Forests"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "From Tree to Forest",
     "sub": "Why one deep tree learns the mistakes, and how a vote removes them",
     "icon": "tree-to-forest"},
    {"id": 1, "title": "Train a Random Forest",
     "sub": "Two random draws per tree, and a test score for free",
     "icon": "forest-grid"},
    {"id": 2, "title": "Feature Importance",
     "sub": "Which file features decide, and what an attacker does with the list",
     "icon": "bar-ranked"},
    {"id": 3, "title": "Tune the Forest",
     "sub": "How many trees are enough, and what extra trees cost",
     "icon": "dial-tuning"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "Why does a random forest judge new files better than one deep decision tree?",
        "options": [
            "Its trees are deeper, so they remember more files",
            "Its trees make different mistakes, and the vote cancels many of them",
            "It removes the wrong verdicts from the training data first",
            "It trains the same tree many times and keeps the best copy",
        ],
        "answer": 1,
        "explanation": "Each tree learns from its own random sample of the files, so each one memorises other mistakes. The vote keeps what the trees agree on. In the lab one tree gets 0.729 of the new files right, and 100 trees get 0.844.",
    },
    {
        "q": "A decision tree with no depth limit reaches 100% training accuracy on malware data. What do you conclude?",
        "options": [
            "The model is ready for production",
            "The data contains no wrong verdicts",
            "Nothing about new files: a tree with no limit can memorise any training set",
            "The tree needs even more depth",
        ],
        "answer": 2,
        "explanation": "A tree with no limit keeps cutting until every training file fits, wrong verdicts included. Only files it has not seen show what it learned. In the lab the same tree drops from 1.000 to 0.729.",
    },
    {
        "q": "Your forest reports an OOB score of 0.837. Which files was each tree judged on?",
        "options": [
            "The training files that this tree did not draw, about 37% of them",
            "The files of the test set",
            "All training files, including the ones it learned from",
            "New files that arrived after training",
        ],
        "answer": 0,
        "explanation": "OOB means out of bag. A sample drawn with replacement misses about 37% of the training files, and those files can test the tree fairly. The test score of 0.844 in the lab confirms the estimate.",
    },
    {
        "q": "Why does a random forest offer only 2 of the 7 features at each cut?",
        "options": [
            "The other 5 features contain errors",
            "It makes every single tree more accurate",
            "scikit-learn cannot compare more than 2 features at a time",
            "So that the trees differ, and one strong feature does not start all of them",
        ],
        "answer": 3,
        "explanation": "With all features on offer, almost every tree would begin with <code>has_packer_sig</code>, and similar trees make the same mistakes. A random choice of 2 costs each tree little and gives the vote more variety.",
    },
    {
        "q": "A customer wants to publish the feature importances of its malware detector. What is the main risk?",
        "options": [
            "Importances change every hour, so the list is out of date",
            "Attackers learn which features to fake first",
            "The list reveals which files are in the training data",
            "There is none, because importances are only averages",
        ],
        "answer": 1,
        "explanation": "In the lab data, the forest catches 99% of the real malware. If the attacker makes the top three features look benign, it catches fewer than 2%. The list is useful inside the team and dangerous outside it.",
    },
    {
        "q": "In the lab, 100 trees score 0.844 and 500 trees score 0.845. The forest will scan files in the traffic path. What do you recommend?",
        "options": [
            "500 trees, because the higher score always wins",
            "1 tree, because it is the fastest",
            "About 100 trees, because five times the work buys almost nothing",
            "It makes no difference to the customer",
        ],
        "answer": 2,
        "explanation": "Every file visits every tree, so 500 trees do five times the work of 100. The gain of 0.1 points is smaller than the difference between two random seeds. Far fewer than 50 trees would cost real accuracy.",
    },
]


CHALLENGES = {
    0: {
        "q": "A threat feed marks 400 copies of one harmless installer as malware, all with the same wrong verdict. You train a random forest on the feed. Will the vote of the trees remove this mistake?",
        "a": "<strong>No.</strong> A vote cancels mistakes that differ from tree to tree, such as single wrong verdicts scattered over the data. These 400 copies look alike, and each tree draws about 63% of them. So nearly every tree learns the same wrong rule, and the forest agrees with itself. The cure is in the data: remove duplicates and check a sample of every large cluster before training.",
    },
    1: {
        "q": "Your forest has an OOB score of 0.837 and a test accuracy of 0.844. What does the close match tell you, and what does it not tell you?",
        "a": "It tells you that the OOB score is an honest estimate here: two sets of unseen files give nearly the same answer. Expect about 84% on new files <strong>that resemble the training data</strong>. It does not tell you how the forest does on next month's malware, because both sets come from the same collection. Keep measuring after the rollout, with files that analysts have checked.",
    },
    2: {
        "q": "Hiding the packer signature alone barely lowers the detection rate of the lab forest, from 99.2% to 98.7%. Faking file entropy alone lowers it to 71%. How would you use this result to make the detector harder to fool?",
        "a": "Test every feature the way an attacker would: change it to a benign value and measure what is still caught. Features that are <strong>cheap to fake and heavy in the forest</strong>, such as entropy, need support. Add features that cost the attacker something, for example what the file does in a sandbox, and combine the forest with other engines. Then keep the importance list inside the team.",
    },
    3: {
        "q": "A customer wants 500 trees \"to be on the safe side\". The forest checks every file that passes the gateway. What do you answer?",
        "a": "100 trees are already on the safe side. In the lab they score 0.844, and 500 trees score 0.845. That gain is <strong>smaller than the luck of the seed</strong>: 20 forests of 100 trees range from 0.841 to 0.846. The price is real, because each file visits every tree, five times the work. Offer a measurement on the customer's own files instead: raise the number of trees until the OOB score stops moving.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage2_intermediate/02_random_forests"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_from_tree_to_forest/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_from_tree_to_forest/handson.md"),
        ("solution", "Solution", f"{_base}/1_from_tree_to_forest/solution_from_tree_to_forest.py")],
    1: [("lecture", "Lecture", f"{_base}/2_train_random_forest/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_train_random_forest/handson.md"),
        ("solution", "Solution", f"{_base}/2_train_random_forest/solution_train_random_forest.py")],
    2: [("lecture", "Lecture", f"{_base}/3_feature_importance/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_feature_importance/handson.md"),
        ("solution", "Solution", f"{_base}/3_feature_importance/solution_feature_importance.py")],
    3: [("lecture", "Lecture", f"{_base}/4_tune_the_forest/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_tune_the_forest/handson.md"),
        ("solution", "Solution", f"{_base}/4_tune_the_forest/solution_tune_the_forest.py")],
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
    return render_template("s2_02/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s2_02/step_{n:02d}.html", **base_ctx(n))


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
