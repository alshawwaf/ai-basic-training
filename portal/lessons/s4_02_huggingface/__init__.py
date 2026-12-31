"""
Lesson 4.2 — HuggingFace Pre-trained Models
Flask Blueprint for the HuggingFace pipelines and semantic search workshop.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s4_02",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s4_02"
LESSON_TITLE = "HuggingFace Pre-trained Models"

# -- Step metadata -----------------------------------------------------------

STEPS = [
    {"id": 0, "title": "Zero-Shot Classification",
     "sub": "Sort log lines into labels you invent, and check the answers",
     "icon": "zero-shot"},
    {"id": 1, "title": "Sentence Embeddings",
     "sub": "Turn a whole sentence into one vector and compare topics",
     "icon": "embedding-vector"},
    {"id": 2, "title": "Semantic Search",
     "sub": "Search security documents by meaning, and know when to say no",
     "icon": "semantic-search"},
    {"id": 3, "title": "Can You Trust This Model?",
     "sub": "Check a model file from a stranger before you load it",
     "icon": "model-parcel"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A log line describes stolen passwords read from LSASS memory. Zero-shot calls it 'system anomaly'. With 'Attack detected:' in front it says 'malicious activity'. Why?",
        "options": [
            "The second call uses a larger model",
            "The model learned from the first call",
            "The model reads the words of the text. It does not know what the event means",
            "The scores are random and change with every call",
        ],
        "answer": 2,
        "explanation": "The event is the same in both calls, only the words changed. Zero-shot works on text that already says what happened, such as an alert title. On raw log lines it found only 4 of 10 attacks in our test. The same weakness lets <strong>an attacker who can write into the log steer the label</strong>.",
    },
    {
        "q": "With <code>all-MiniLM-L6-v2</code>, 'The host is infected' and 'The host is not infected' score <strong>0.95</strong>. What does the number tell you?",
        "options": [
            "Both sentences are about the same topic",
            "Both sentences say the same thing",
            "95 of 100 letters are equal",
            "The model is 95% sure that the host is infected",
        ],
        "answer": 0,
        "explanation": "Cosine similarity compares the direction of two vectors. Sentences about the same topic point in a similar direction, also when they state the opposite. So similarity <strong>finds related texts, but it does not decide</strong> what is true or dangerous.",
    },
    {
        "q": "A customer wants to change the embedding model of a search system that already holds 100,000 documents. What has to happen?",
        "options": [
            "Nothing, all embedding models share the same space",
            "Only the questions have to use the new model",
            "The old vectors must be cut to the new length",
            "All documents must be encoded again with the new model",
        ],
        "answer": 3,
        "explanation": "Vectors from two models have nothing to do with each other, even if they have the same length. Documents and questions must come from the <strong>same model</strong>, so a change means building the whole index again.",
    },
    {
        "q": "An analyst looks for reports that mention one exact file hash. Which search fits?",
        "options": [
            "Semantic search, because it understands the hash",
            "Semantic search with a high minimum score",
            "Keyword search, because the exact string counts",
            "Zero-shot classification with the hash as a label",
        ],
        "answer": 2,
        "explanation": "A hash, an IP address or a CVE number says almost nothing to a model that learned from sentences. When we searched 20 lines for their CVE numbers, keyword search was right every time and semantic search at most 3 times. Many products run both kinds: <strong>hybrid search</strong>.",
    },
    {
        "q": "Somebody asks a security knowledge base for pizza restaurants, and semantic search returns an article on network segmentation. What prevents this?",
        "options": [
            "A minimum score, chosen with test questions",
            "A larger number of results",
            "Encoding the question twice",
            "Removing the article on network segmentation",
        ],
        "answer": 0,
        "explanation": "A search ranks what it has, so something is always first. A minimum score lets it say 'nothing found'. In our test 0.2 rejected all 8 off-topic questions and kept 17 of 18 good answers, while 0.4 lost half of them. <strong>The right number depends on the model and the documents</strong>, so test it.",
    },
    {
        "q": "A new model page shows 240,000 downloads in one day. The weights are in <code>safetensors</code>, the scan found nothing, and the text asks you to run <code>loader.py</code> first. What do you make of it?",
        "options": [
            "Safe, because safetensors files cannot run code",
            "Do not run it: the script runs with your rights, whatever format the weights have",
            "Safe, because so many people cannot be wrong",
            "Safe, as long as you pin the revision before you run the script",
        ],
        "answer": 1,
        "explanation": "The format protects you only from the weight file. A script in the same repository is <strong>an ordinary program from a stranger</strong>. A real case in May 2026 looked like this, and its downloads were probably inflated. Pinning makes sure that you get the same file again, also when that file is harmful.",
    },
]


CHALLENGES = {
    0: {
        "q": "The line 'DNS query to known C2 domain at 3 AM from accounting workstation' gets the label 'C2 communication' with 0.62. The other labels are 'lateral movement', 'data exfiltration' and 'normal activity'. If you write 'rare domain' instead of 'known C2 domain', the model answers 'lateral movement' with 0.84. A customer wants to label raw DNS logs this way. What do you tell them?",
        "a": "The first answer looks clever, but the label was already in the text: the line says 'C2'. Without that word the model guesses, and <strong>the wrong answer has the higher score</strong>. Raw DNS logs never say 'C2', so they are the second case. Zero-shot fits text that already describes what happened, such as alert titles or tickets. For raw logs use a detection rule or a model trained on labelled logs. In both cases, measure first: take lines with known answers and count the attacks found and the false alarms.",
    },
    1: {
        "q": "A colleague wants to raise an alert whenever a new event scores above 0.7 against a list of known attack descriptions. What goes wrong, and what is similarity good for instead?",
        "a": "'Administrator created a new user account on DC-01' scores <strong>0.79</strong> with the same sentence about an attacker, so normal work raises alerts all day. At the same time an attack in unusual words stays below the limit: 'The server is not responding' and 'The host is down' mean the same and reach only 0.44. The score measures the <strong>topic</strong>, not the intent. It is good for grouping duplicate tickets, for finding past incidents that resemble this one, and for collecting candidates that a rule or a person then judges.",
    },
    2: {
        "q": "The knowledge base holds a ransomware playbook. Somebody asks 'someone encrypted our file server, what now?', and the playbook comes last of six documents with a score of 0.05. What would you change?",
        "a": "Look at what was encoded. The text of the playbook lists phases and never says 'ransomware' or 'encrypted'. Three changes help. <strong>Encode the title with the text</strong>: the playbook moves to place 2 (0.25). <strong>Add a sentence in the words of the user</strong>, such as 'Files are encrypted and attackers demand money', right after the title: it moves to place 1 (0.34). And <strong>keep a list of test questions with known answers</strong>, so that you notice such gaps before a user does. A lower minimum score alone would not help, because five other documents would still rank higher.",
    },
    3: {
        "q": "A data team at a customer downloads models from a public hub straight to its servers. 'It is fine,' they say, 'the hub scans everything, and we only take safetensors.' What is right about that, what is missing, and which two rules would you suggest first?",
        "a": "Right: a safetensors file holds numbers and no instructions, and a scan finds known malware. Missing: <strong>the scripts next to the weights</strong>, the setting that runs code from the repository, a name that only looks familiar, the licence, and a version that can change overnight. In May 2026 a copied model page reached the top of the trends with a script that stole passwords. Two rules to start with: servers load models only from <strong>an internal copy that somebody has approved</strong>, and every model is named with its <strong>pinned revision and hash</strong> in one list. That list also answers the auditor who asks which AI you run.",
    },
}

# -- Course materials mapping ------------------------------------------------

_base = "curriculum/stage4_genai/02_huggingface"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_zero_shot_classification/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_zero_shot_classification/handson.md"),
        ("solution", "Solution", f"{_base}/1_zero_shot_classification/solution_zero_shot_classification.py")],
    1: [("lecture", "Lecture", f"{_base}/2_sentence_embeddings/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_sentence_embeddings/handson.md"),
        ("solution", "Solution", f"{_base}/2_sentence_embeddings/solution_sentence_embeddings.py")],
    2: [("lecture", "Lecture", f"{_base}/3_semantic_search/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_semantic_search/handson.md"),
        ("solution", "Solution", f"{_base}/3_semantic_search/solution_semantic_search.py")],
    3: [("lecture", "Lecture", f"{_base}/4_can_you_trust_this_model/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_can_you_trust_this_model/handson.md"),
        ("solution", "Solution", f"{_base}/4_can_you_trust_this_model/solution_can_you_trust_this_model.py")],
}


# -- Helper ------------------------------------------------------------------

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


# -- Routes ------------------------------------------------------------------

@bp.route("/")
def index():
    return render_template("s4_02/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s4_02/step_{n:02d}.html", **base_ctx(n))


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
