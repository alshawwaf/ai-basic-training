"""
Lesson 2.2 — Random Forests
Flask Blueprint for the malware classification with random forests workshop.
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
     "sub": "Why a single tree overfits and how bagging fixes it",
     "icon": "tree-to-forest"},
    {"id": 1, "title": "Train a Random Forest",
     "sub": "RandomForestClassifier, OOB score, tree vs forest",
     "icon": "forest-grid"},
    {"id": 2, "title": "Feature Importance",
     "sub": "Stable importance rankings across many trees",
     "icon": "bar-ranked"},
    {"id": 3, "title": "Tune the Forest",
     "sub": "n_estimators sweep, max_features, learning curve",
     "icon": "dial-tuning"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "What is the core idea of a Random Forest, and why does it work better than a single tree?",
        "options": [
            "It uses larger trees that can memorise more data",
            "It trains many trees on bootstrap samples and averages them &mdash; bagging cancels out individual trees' overfitting noise",
            "It uses gradient descent instead of splits",
            "It runs the same tree many times for redundancy",
        ],
        "answer": 1,
        "explanation": "A Random Forest is <strong>bagging</strong>: train N trees on N different bootstrap samples, then average their votes. Each individual tree overfits its sample, but the trees make different mistakes, so averaging them produces a model that <em>generalises</em> much better than any single tree. In the lab, one tree scores 0.729 on new files and the forest 0.844.",
    },
    {
        "q": "You set <code>oob_score=True</code> and get OOB accuracy = 0.837. Your test set accuracy is 0.844. What does this tell you?",
        "options": [
            "OOB and test scores should never match",
            "The model is generalising well &mdash; OOB acts as built-in cross-validation, and the close match shows the estimate can be trusted",
            "The model is overfitting",
            "OOB is broken when it matches the test score",
        ],
        "answer": 1,
        "explanation": "Each tree in the forest never sees ~37% of the data (those are its <strong>out-of-bag samples</strong>). Predicting on those gives a free, built-in validation estimate. When OOB closely matches your held-out test score, you have strong evidence the model will perform similarly in production.",
    },
    {
        "q": "Why should you be cautious about <strong>publishing</strong> a Random Forest's feature importances when it's used for security?",
        "options": [
            "They are usually wrong",
            "Once attackers know which features the model relies on, they can craft inputs that manipulate those exact features &mdash; adversarial evasion",
            "They reveal trade secrets about scikit-learn",
            "They violate GDPR",
        ],
        "answer": 1,
        "explanation": "If your malware classifier puts a lot of weight on <code>file_entropy</code>, an attacker can <strong>pad the binary</strong> to lower entropy and bypass detection. Feature importances are useful internally for debugging, but they're an attack surface when exposed externally.",
    },
    {
        "q": "You sweep <code>n_estimators</code> from 1 to 500. Accuracy is within 0.5% of its best from 50 trees on, but training time keeps climbing. What do you recommend?",
        "options": [
            "Use 500 trees &mdash; more is always better",
            "At least 50 trees, the elbow of the learning curve, and 100 as a safe default; many more add cost for almost no accuracy",
            "Use 10 trees &mdash; fastest is best",
            "It doesn't matter",
        ],
        "answer": 1,
        "explanation": "The <strong>elbow</strong> of the curve is the minimum. In the lab, 50 trees score 0.842, 100 trees 0.844 and 500 trees 0.845. Going from 100 to 500 trees costs about 5x the CPU and memory for 0.1 points &mdash; in a security pipeline processing millions of events/day, that slowdown matters and the accuracy gain doesn't.",
    },
    {
        "q": "A single deep decision tree gets 100% training accuracy on a malware dataset. Should you ship it?",
        "options": [
            "Yes &mdash; 100% accuracy is the best you can do",
            "No &mdash; 100% on training is a red flag for overfitting; it has memorised the training samples and will fail on novel malware",
            "Yes, but only if test accuracy is also 100%",
            "Only after retraining 5 more times",
        ],
        "answer": 1,
        "explanation": "100% training accuracy with an unbounded tree means it has <strong>memorised</strong> every sample, including noise. The test accuracy will be much lower (0.729 in the lab), and the production accuracy on new malware variants will be lower still. This is precisely the gap a Random Forest is designed to close.",
    },
]


CHALLENGES = {
    0: {
        "q": "A single decision tree with no depth limit reaches 100% training accuracy on your malware dataset. Is that good news?",
        "a": "No -- it is a <strong>red flag</strong>. 100% training accuracy with an unbounded tree means the tree has memorised every training sample, including noise and outliers. On new malware samples it has never seen, accuracy drops significantly. This is <strong>overfitting</strong>. Bagging (Random Forest) fixes this by averaging many trees, each trained on a different bootstrap sample, which cancels out the individual trees' memorised noise.",
    },
    1: {
        "q": "You train a Random Forest with oob_score=True and get OOB accuracy of 0.837. Your test accuracy is 0.844. What does the close match tell you?",
        "a": "The close match between OOB and test accuracy is a <strong>good sign</strong>. OOB samples are data points each tree never saw during training (~37% per tree), so OOB accuracy is a built-in cross-validation estimate. When it closely matches the held-out test score, it shows that the estimate can be trusted: expect about 84% on new files that resemble the training data. In a SOC context, new malware families can still look different, so keep measuring in production.",
    },
    2: {
        "q": "Your random forest ranks file_entropy among its most important features for malware detection. An attacker learns this. What could they do?",
        "a": "The attacker could craft malware with <strong>artificially lowered entropy</strong> -- for example, by padding the binary with structured data or using a custom packer that produces output with entropy similar to benign files. This is <strong>adversarial evasion</strong>: once attackers know which features the model relies on, they can manipulate those exact features. This is why security teams should <strong>not publicise model feature importances</strong> and should use diverse, hard-to-manipulate features.",
    },
    3: {
        "q": "You sweep n_estimators from 1 to 500. Accuracy is within 0.5% of its best from 50 trees on, but training time keeps climbing. What do you recommend?",
        "a": "Recommend <strong>at least 50 trees</strong> (the elbow of the learning curve) and 100 as a safe default. In the lab, 50 trees score 0.842, 100 trees 0.844 and 500 trees 0.845. In a security pipeline processing thousands of PE files per hour, <strong>inference speed matters</strong>. A 500-tree forest does 5x the work of a 100-tree forest with negligible accuracy gain. Always pick the <strong>most cost-effective</strong> configuration -- especially when the model runs in a real-time detection pipeline.",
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
