"""
Lesson 1.3: Logistic Regression
Flask Blueprint for the phishing URL classifier.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s1_03",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s1_03"
LESSON_TITLE = "Logistic Regression"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "From Regression to Classification",
     "sub": "Why a straight line fails at yes or no, and how the sigmoid fixes it",
     "icon": "sigmoid-curve"},
    {"id": 1, "title": "Feature Engineering for URLs",
     "sub": "Turn a web address into eight numbers a model can learn from",
     "icon": "url-tokens"},
    {"id": 2, "title": "Train and Evaluate",
     "sub": "Scale the features, train the model, count its four kinds of outcome",
     "icon": "train-evaluate"},
    {"id": 3, "title": "From Probability to Decision",
     "sub": "The model gives a probability; you choose where an alert begins",
     "icon": "threshold-slider"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "Why is linear regression a poor choice for the question 'is this URL phishing?'",
        "options": [
            "It is too slow for large numbers of URLs",
            "Its output has no limits, so it cannot be read as a probability",
            "It accepts only one feature at a time",
            "It cannot be trained on labels of 0 and 1",
        ],
        "answer": 1,
        "explanation": "In the lab the straight line gives &minus;0.33 for a URL of 5 characters and 6.67 for one of 500. Neither is a probability. Logistic regression sends the same kind of score through the <strong>sigmoid</strong>, which always returns a value between 0 and 1.",
    },
    {
        "q": "The score <code>z</code> of a URL is exactly 0. Which probability does the sigmoid return?",
        "options": [
            "0: certainly legitimate",
            "1: certainly phishing",
            "0.5: the model is undecided",
            "It depends on the weights",
        ],
        "answer": 2,
        "explanation": "The sigmoid of 0 is always 0.5. This point is the <strong>decision boundary</strong>. In the lab's model with one feature it lies at a URL length of 62 characters. The weights decide which URLs land there, not what the sigmoid does with a 0.",
    },
    {
        "q": "A user clicks <code>https://www.bank.example@203.0.113.5/login</code>. Which server does the browser contact?",
        "options": [
            "203.0.113.5",
            "www.bank.example",
            "Both, one after the other",
            "None, because the address is not valid",
        ],
        "answer": 0,
        "explanation": "In the host part, everything before the <code>@</code> is a user name. The real host comes after it. That is why <code>has_at_symbol</code> is worth counting, and why it takes security knowledge to choose good features.",
    },
    {
        "q": "Why do you fit the <code>StandardScaler</code> on the training data only?",
        "options": [
            "The test data is too small to calculate an average",
            "Fitting it twice would double the values",
            "The test data does not need scaling",
            "The average and spread of the test data would leak into the model's preparation",
        ],
        "answer": 3,
        "explanation": "The test set stands for URLs that nobody has seen yet, so nothing may be learned from it, not even an average. The test data is still scaled, but with the mean and spread of the <strong>training</strong> data: <code>transform()</code> instead of <code>fit_transform()</code>.",
    },
    {
        "q": "The test run gives TN = 88, FP = 12, FN = 9 and TP = 91. What share of the <strong>alerts</strong> is real?",
        "options": [
            "91%, because 91 of 100 phishing URLs were caught",
            "88%, because 91 of 103 alerts were phishing",
            "89.5%, because 179 of 200 answers were right",
            "12%, because 12 URLs were flagged by mistake",
        ],
        "answer": 1,
        "explanation": "The alerts are everything the model flagged: 91 + 12 = 103. Of these, 91 were phishing, so <strong>precision</strong> is 88%. The 91% is recall (the share of attacks caught) and the 89.5% is accuracy.",
    },
    {
        "q": "You lower the threshold from 0.5 to 0.3. What happens to the alerts?",
        "options": [
            "Fewer alerts, and more of them are real",
            "The same alerts, because the model did not change",
            "More alerts: more phishing is caught, and more alerts are false",
            "More alerts, and every additional one is real",
        ],
        "answer": 2,
        "explanation": "A lower bar lets less certain cases through as alerts. In the lab the number of alerts rises from 103 to 111: one more attack is caught and seven more legitimate URLs are flagged. <strong>Recall rises, precision falls.</strong>",
    },
]


CHALLENGES = {
    0: {
        "q": "The model gives URL A a score of z = 2 and URL B a score of z = 4. A colleague says: 'So B is twice as likely to be phishing.' Is that right?",
        "a": "No. The sigmoid is a curve, so doubling the score does not double the probability. A gets <strong>0.88</strong> and B gets <strong>0.98</strong>. The step from 2 to 4 adds only 10 points, because the curve is already flat there. Near the middle the same step is worth far more: from \u22121 to +1 the probability jumps from 0.27 to 0.73.",
    },
    1: {
        "q": "A customer says: 'This link has a padlock, so our filter should let it pass.' What would the model in this lesson make of <code>uses_https = 1</code>, and what else would it look at?",
        "a": "It would take HTTPS as a <strong>weak</strong> hint for legitimate, no more. In the lab data 82% of the legitimate URLs use it, but so do 63% of the phishing URLs. A certificate encrypts the connection; it does not say who runs the server. A long address, extra subdomains, hyphens or an @ sign can easily outweigh the padlock, because the model adds up <strong>all eight</strong> features.",
    },
    2: {
        "q": "A vendor tests a filter on 1,000 URLs, 100 of them phishing. The result is 95% accuracy and 60% recall. How many attacks got through, and why does the accuracy still look good?",
        "a": "Recall of 60% means that 60 of the 100 attacks were caught, so <strong>40 got through</strong>. Accuracy counts all 1,000 URLs: 50 wrong answers make 95%. The 900 legitimate URLs are easy points and hide the misses. A filter that never raises an alert would already score 90%. So ask for recall and precision, not for accuracy alone.",
    },
    3: {
        "q": "In the lab half of the URLs are phishing. A real gateway checks 100,000 URLs a day, and 1 in 100 is phishing. At threshold 0.5 the model catches 91% of the phishing and flags 12% of the legitimate URLs. How many alerts a day is that, and how many are real?",
        "a": "There are 1,000 phishing URLs and 99,000 legitimate ones. The model catches <strong>910</strong> attacks and raises <strong>11,880</strong> false alarms. That is 12,790 alerts, and only about <strong>7% of them are real</strong>, compared with 88% in the lab. The model is the same; attacks are rarer. So a threshold has to be chosen on data with a realistic share of attacks, and here it would have to be much higher.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage1_classic_ml/03_logistic_regression"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_from_regression_to_classification/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_from_regression_to_classification/handson.md"),
        ("solution", "Solution", f"{_base}/1_from_regression_to_classification/solution_from_regression_to_classification.py")],
    1: [("lecture", "Lecture", f"{_base}/2_feature_engineering_urls/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_feature_engineering_urls/handson.md"),
        ("solution", "Solution", f"{_base}/2_feature_engineering_urls/solution_feature_engineering_urls.py")],
    2: [("lecture", "Lecture", f"{_base}/3_train_and_evaluate/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_train_and_evaluate/handson.md"),
        ("solution", "Solution", f"{_base}/3_train_and_evaluate/solution_train_and_evaluate.py")],
    3: [("lecture", "Lecture", f"{_base}/4_threshold_tuning/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_threshold_tuning/handson.md"),
        ("solution", "Solution", f"{_base}/4_threshold_tuning/solution_threshold_tuning.py")],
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
    return render_template("s1_03/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s1_03/step_{n:02d}.html", **base_ctx(n))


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
