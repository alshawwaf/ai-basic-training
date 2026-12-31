"""
Lesson 2.3: k-Means Clustering
Flask Blueprint: group unlabelled network traffic and flag what fits no group.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s2_03",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s2_03"
LESSON_TITLE = "k-Means Clustering"

# ── Step metadata ───────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "Learning Without Labels",
     "sub": "Find the odd connections when nobody has marked the attacks",
     "icon": "unlabeled-cloud"},
    {"id": 1, "title": "How K-Means Works",
     "sub": "Watch four centres sort the traffic by distance",
     "icon": "kmeans-cluster"},
    {"id": 2, "title": "Choosing K",
     "sub": "Two curves and your knowledge of the network set the number of groups",
     "icon": "elbow-curve"},
    {"id": 3, "title": "Anomaly Scoring",
     "sub": "Turn distance into an alarm, and see it age when the network changes",
     "icon": "anomaly-outlier"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "Your customer has 2 million connection logs and <strong>no labelled attack</strong>. What can you still build?",
        "options": [
            "Nothing, because every model needs labelled examples",
            "A supervised classifier that invents its own labels",
            "A baseline of normal traffic that flags connections far from every usual group",
            "A list of signatures for all known attacks in the logs",
        ],
        "answer": 2,
        "explanation": "Unsupervised learning needs no answers. Normal traffic repeats itself and forms dense groups, so the model can learn them from the rows alone. What lies far from every group gets an alert. The price is that the model knows rare, not bad: a harmless first backup is flagged too.",
    },
    {
        "q": "Which two moves does K-Means repeat until nothing changes?",
        "options": [
            "Assign each point to its nearest centroid, then move each centroid to the average of its points",
            "Split the largest group in two, then remove the smallest group",
            "Compare each point with its label, then correct the weights",
            "Drop the weakest feature, then measure the accuracy again",
        ],
        "answer": 0,
        "explanation": "Assign, move, repeat. No label takes part. The loop only improves the current state, so a bad start can end in a poor but stable result. That is why <code>n_init=10</code> runs it ten times and keeps the tightest groups.",
    },
    {
        "q": "You forget <code>StandardScaler</code>. <code>bytes_sent</code> runs up to 229,000 and <code>duration_seconds</code> up to 487. What happens?",
        "options": [
            "K-Means stops with an error message",
            "Nothing, because K-Means scales the features itself",
            "The groups stay the same, but training takes longer",
            "The byte counts decide almost every distance and the other features stop counting",
        ],
        "answer": 3,
        "explanation": "There is no error, which makes this mistake dangerous. In the lab the two byte counts make up more than 99.9% of the raw distance. Among the 150 most distant connections there are then 19 attacks. With scaled features there are 63.",
    },
    {
        "q": "The silhouette score is 0.466 at K=4 and 0.461 at K=5. What is the best way to choose?",
        "options": [
            "Take K=10, because inertia is lowest there",
            "Look into the groups and take the smallest K whose groups you can name",
            "Take the average of both and round it up",
            "Repeat the measurement until K=5 wins",
        ],
        "answer": 1,
        "explanation": "A difference of 0.005 is too small to decide. In the lab the four groups are web, DNS, remote admin and file transfer. The fifth only collects connections with two or more failures, which is not a behaviour. Inertia cannot decide either: it always falls when K grows.",
    },
    {
        "q": "At the 95th percentile the lab raises 150 alerts and catches 63 of 90 attacks. Why does doubling the alerts to 300 find only 8 more?",
        "options": [
            "The remaining attacks copy normal traffic and score just as low",
            "K-Means can never flag more than 150 connections",
            "The other attacks were removed by the scaler",
            "The threshold has no influence on the number of attacks caught",
        ],
        "answer": 0,
        "explanation": "A distance can only find what is distant. The quiet attacks sit inside a group, so a lower threshold adds mostly false alarms: precision drops from 0.42 to 0.24. Other controls, such as prevention and rules, have to cover them.",
    },
    {
        "q": "Your threshold flagged 5% of the traffic. A week later it flags <strong>20%</strong>, and the customer has rolled out a new video app. What should you do first?",
        "options": [
            "Raise the threshold until the alerts are back at 5%",
            "Switch the detection off, because the model is broken",
            "Check that the new traffic is the app, then retrain the baseline with it",
            "Report 20% of the connections as attacks",
        ],
        "answer": 2,
        "explanation": "This is <strong>concept drift</strong>: normal has changed and the baseline has not. A higher threshold would hide the app and real attacks alike. Retraining gives the new traffic a centre of its own. Look before you retrain, or an intruder may become part of normal.",
    },
]


CHALLENGES = {
    0: {
        "q": "A customer has 2 million connection logs from last month and no labelled attack. How would you explain that detection is possible anyway, and what would you promise, and not promise?",
        "a": "Possible: normal traffic repeats itself, so it forms dense groups by rate, bytes, ports and duration. A model can learn these groups <strong>without a label</strong> and flag connections that are far from all of them. Promise a list of unusual connections, including kinds of attack nobody has seen before. Do not promise a verdict or full coverage. The model knows <strong>rare, not bad</strong>, so harmless surprises appear in the list. An attack that copies normal traffic does not appear at all.",
    },
    1: {
        "q": "You draw the four clusters with PCA, and two of them overlap heavily. A colleague says K-Means has failed. How do you check whether that is true?",
        "a": "Do not judge by the picture. PCA squeezes six features into two axes and keeps only <strong>60% of the spread</strong> in the lab. Remote admin and file transfer overlap there, yet K-Means separates them in six dimensions. Check with numbers: compare the average connection of both clusters, feature by feature. If session length or bytes differ clearly, the split is real. If the averages are nearly the same, K is probably too large. The next step adds a score for this question, the silhouette.",
    },
    2: {
        "q": "The inertia curve bends at K=3, but the silhouette score peaks at K=4. Which do you choose, and how do you defend it to the customer?",
        "a": "Start with <strong>K=4</strong>. Inertia measures only how tight the groups are and falls with every extra group. The silhouette also measures how far apart they are. Then test it: look into the groups at K=3 and K=4. If the fourth group is a behaviour the customer can name, such as remote admin apart from file transfer, you have your reason. If it is a mix that nobody can explain, stay with 3. The scores suggest candidates, and the <strong>meaning of the groups</strong> decides.",
    },
    3: {
        "q": "You set the threshold at the 95th percentile. A week later, 20% of the connections are flagged. What are the possible causes, and in which order do you check them?",
        "a": "First look at what is flagged. If most of it is one new kind of traffic, find out where it comes from. A new application, a moved server or a changed backup points to <strong>concept drift</strong>: normal has changed and the baseline is old. Confirm it with the customer, then <strong>retrain</strong> on recent traffic. If nobody can explain it, treat it as an incident, because a flood or a large data transfer looks the same at first. Raising the threshold is the wrong answer in both cases: it only makes the change invisible.",
    },
}

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage2_intermediate/03_clustering_anomaly"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_unsupervised_framing/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_unsupervised_framing/handson.md"),
        ("solution", "Solution", f"{_base}/1_unsupervised_framing/solution_unsupervised_framing.py")],
    1: [("lecture", "Lecture", f"{_base}/2_kmeans_and_visualisation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_kmeans_and_visualisation/handson.md"),
        ("solution", "Solution", f"{_base}/2_kmeans_and_visualisation/solution_kmeans_and_visualisation.py")],
    2: [("lecture", "Lecture", f"{_base}/3_choosing_k/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_choosing_k/handson.md"),
        ("solution", "Solution", f"{_base}/3_choosing_k/solution_choosing_k.py")],
    3: [("lecture", "Lecture", f"{_base}/4_anomaly_scoring/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_anomaly_scoring/handson.md"),
        ("solution", "Solution", f"{_base}/4_anomaly_scoring/solution_anomaly_scoring.py")],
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
    return render_template("s2_03/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s2_03/step_{n:02d}.html", **base_ctx(n))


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
