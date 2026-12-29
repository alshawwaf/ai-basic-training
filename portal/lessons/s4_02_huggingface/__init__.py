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
     "sub": "Classify security logs with no training data",
     "icon": "zero-shot"},
    {"id": 1, "title": "Sentence Embeddings",
     "sub": "Encode sentences as vectors for semantic comparison",
     "icon": "embedding-vector"},
    {"id": 2, "title": "Semantic Search",
     "sub": "Build a search engine over a security knowledge base",
     "icon": "semantic-search"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "What's the killer feature of <strong>zero-shot classification</strong> for security teams?",
        "options": [
            "It's faster than supervised learning",
            "You can classify text against any set of labels you invent &mdash; without training a model or labelling a single example",
            "It always achieves 100% accuracy",
            "It runs on the CPU",
        ],
        "answer": 1,
        "explanation": "Zero-shot classification uses a pre-trained NLI model that judges whether one sentence follows from another. You give it text and a list of candidate labels (e.g. 'phishing', 'C2 traffic', 'normal'), and it ranks them. <strong>No training data needed</strong> to start. You still need some labelled examples to check the answers: the model always picks one of your labels, also when none of them fits.",
    },
    {
        "q": "What does a <strong>sentence embedding</strong> capture about a sentence?",
        "options": [
            "Its spelling and punctuation",
            "Its semantic meaning compressed into a fixed-length vector, so semantically similar sentences have similar vectors",
            "The length of the sentence",
            "Its language",
        ],
        "answer": 1,
        "explanation": "A sentence embedding turns 'User logged in from VPN' and 'Employee accessed system remotely via VPN' into similar vectors (cosine similarity 0.69) despite using different words. This is the foundation of semantic search &mdash; <strong>matching by meaning rather than keywords</strong>.",
    },
    {
        "q": "What can semantic search do in a SOC knowledge base that keyword search cannot?",
        "options": [
            "Semantic search uses fewer servers",
            "It matches paraphrases and synonyms; a query for 'how to detect credential dumping' will surface chunks about Mimikatz and LSASS even if those exact words aren't in the query",
            "Keyword search is illegal",
            "Semantic search runs on the GPU only",
        ],
        "answer": 1,
        "explanation": "Keyword search misses paraphrases. Semantic search converts both query and documents to vectors, then matches by meaning &mdash; in the lab, 'how to stop credential theft' finds the Mimikatz document first (0.4074), although its text never says 'theft'. For exact strings such as CVE numbers, IP addresses and hashes, <strong>keyword search is the better tool</strong>.",
    },
    {
        "q": "An attacker who knows your zero-shot labels could use that knowledge to evade detection. How?",
        "options": [
            "By guessing the model's password",
            "By crafting log entries phrased to push classification toward 'normal activity' or away from threat labels &mdash; an adversarial NLI evasion",
            "By overloading the API",
            "By renaming files",
        ],
        "answer": 1,
        "explanation": "<strong>Label design controls model output</strong>. If your candidate labels are public, an attacker can phrase malicious activity in language that your NLI classifier scores as 'normal'. Defense: keep label sets internal, add ensemble checks, and combine with other detection layers.",
    },
    {
        "q": "Cosine similarity between 'User logged in from VPN' and 'Employee accessed system remotely via VPN' is <strong>0.69</strong> with <code>all-MiniLM-L6-v2</code>. What does this number mean?",
        "options": [
            "69% accuracy",
            "The vectors point in a similar direction in embedding space &mdash; the sentences are about the same thing",
            "69 of 100 words match",
            "The first sentence is 69% as long",
        ],
        "answer": 1,
        "explanation": "<strong>Cosine similarity</strong> measures the angle between two vectors. 1.0 means they point the same way, about 0 means unrelated. 'Pizza delivery at noon' gets only 0.04 with the first sentence. A high score means the <strong>same topic</strong>, not the same statement: 'The host is infected' and 'The host is not infected' score 0.95.",
    },
]


CHALLENGES = {
    0: {
        "q": "Classify 'DNS query to known C2 domain at 3 AM from accounting workstation' using candidate labels: data exfiltration, lateral movement, C2 communication, normal activity. Which label wins? Now add 'scheduled backup' as a fifth label -- does the ranking change?",
        "a": "<strong>C2 communication</strong> wins with 0.62, because the text itself says 'C2'. Lateral movement is second (0.35). With 'scheduled backup' as a fifth label C2 still wins (0.60), and the ranking stays the same. Now replace 'known C2 domain' with 'rare domain': the model picks lateral movement (0.84), although nothing in the text points to it. So <strong>the wording of the log and your choice of labels control the output</strong>. An attacker who understands your labels could craft log entries that push classification toward 'normal activity' -- this is an adversarial evasion technique against NLI-based classifiers.",
    },
    1: {
        "q": "Encode these two sentences: 'User logged in from VPN' and 'Employee accessed system remotely via VPN'. What is their cosine similarity? Now encode 'Pizza delivery at noon'. How does its similarity compare to the first two?",
        "a": "With <code>all-MiniLM-L6-v2</code> the VPN sentences score <strong>0.69</strong>, because they say almost the same thing in different words. The pizza sentence scores only <strong>0.04</strong> and <strong>0.09</strong> with them. Compare scores with each other: there is no fixed number that means 'the same'. This is the foundation of semantic search: <strong>matching by meaning</strong>. A keyword search for 'logged in' would miss the second sentence entirely, but embeddings capture the shared meaning.",
    },
    2: {
        "q": "Your knowledge base has 50 security advisories. A SOC analyst queries 'how to detect credential dumping'. The top result is about Mimikatz and LSASS. But the second result is about password spraying. Is this a retrieval failure? Why or why not?",
        "a": "Not a failure -- it is a <strong>semantic neighbourhood effect</strong>. Password spraying and credential dumping are both credential-theft techniques, so their embeddings can be close in vector space. In the example above, a phishing sentence takes second place (0.351) right behind Mimikatz (0.380). In a security context, this is actually <strong>useful</strong>: related techniques surface together. However, for precise retrieval you might need to <strong>re-rank</strong> results or use hybrid search (semantic + keyword) to separate closely related but distinct techniques.",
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
