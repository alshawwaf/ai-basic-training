"""
Lesson 4.4 — RAG (Retrieval-Augmented Generation)
Flask Blueprint for the RAG pipeline workshop.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s4_04",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s4_04"
LESSON_TITLE = "Retrieval-Augmented Generation"

# -- Step metadata -----------------------------------------------------------

STEPS = [
    {"id": 0, "title": "Vector Databases",
     "sub": "Find texts by meaning, and know when a keyword is better",
     "icon": "vector-db"},
    {"id": 1, "title": "Document Chunking",
     "sub": "Cut documents so that every fact stays whole",
     "icon": "chunk-doc"},
    {"id": 2, "title": "Retrieval",
     "sub": "Test the search on its own, then repair it",
     "icon": "retrieval-match"},
    {"id": 3, "title": "The Full RAG Pipeline",
     "sub": "Put the right chunks and clear rules into one prompt",
     "icon": "rag-pipeline"},
]

CHALLENGES = {
    0: {
        "q": "A search in your ticket system for <code>credential theft</code> returns 3 tickets. You suspect that colleagues described more cases in other words. How would a vector database help, what do you need to build one, and what would you still search by keyword?",
        "a": "It also finds tickets about <em>stolen session tokens</em> or <em>a password typed into a fake login page</em>, because they mean something similar. You need <strong>an embedding model</strong>, one pass over all tickets to <strong>encode them once</strong>, and <strong>a store</strong> for the vectors. The search text goes through the same model. Keep the keyword search for names: CVE numbers, host names, hashes and tools. With the small model of this lesson, <em>LSASS memory dumping</em> scores only 0.16 against <em>credential theft</em>. That is why many systems run both searches.",
    },
    1: {
        "q": "You cut a 1,000-word advisory into chunks of 100 words, first without overlap and then with an overlap of 20 words. How many chunks do you get each time, and what do the extra chunks buy you?",
        "a": "Without overlap you get <strong>10 chunks</strong>. With overlap a new chunk starts every 80 words, so you get <strong>13</strong>. You store about a quarter more words. In return, every passage of up to 21 words is whole in at least one chunk, wherever the cut lands. A longer sentence can still be cut. In clean prose, cutting between sentences does the same without storing anything twice.",
    },
    2: {
        "q": "Your knowledge base has one chunk about <em>SSH brute force detection</em> and one about <em>SSH key rotation best practices</em>. Somebody asks: <em>How to secure SSH?</em> Which one should come first, and can the search know that?",
        "a": "It depends on who asks. An incident responder wants the detection, an auditor wants the key rotation. The search cannot know: with <code>all-MiniLM-L6-v2</code> the two titles score 0.53 and 0.49, which is close to a tie, and a few more words can swap them. So send <strong>both</strong> chunks to the model, or <strong>filter by metadata</strong> such as document type or role. A re-ranker sorts more carefully, but it does not know the person either.",
    },
    3: {
        "q": "Your assistant tells an analyst to switch off the LSASS alerts, and it cites a page from the company wiki. The prompt contains the rule to answer ONLY from the context. What went wrong, and what do you check first?",
        "a": "The rule worked: the answer came from the context. <strong>The context was bad.</strong> Look at the retrieved chunks first, then at the page: who wrote it, and when? If somebody planted it, remove it and encode the index again. Then close the door: decide <strong>who may add documents</strong>, index only sources that you trust, and inspect retrieved text before the model reads it. No prompt rule can tell a false document from a true one.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "What does a <strong>vector database</strong> find that a keyword search misses?",
        "options": [
            "Rows in a table that match an exact value",
            "Texts with a similar meaning that use other words",
            "Texts that contain the same word more often",
            "Typing errors in the stored documents",
        ],
        "answer": 1,
        "explanation": "It compares vectors, and vectors stand for meaning. The text <em>Files were encrypted and a ransom note appeared</em> scores 0.66 against <em>ransomware</em>, although the word is not in it. A keyword search never returns that text.",
    },
    {
        "q": "An analyst searches for <code>CVE-2021-44228</code>. The vector search gives three different CVE numbers almost the same score. What helps most?",
        "options": [
            "Send more results to the analyst",
            "Encode every document twice",
            "Run a keyword search as well and merge the results",
            "Remove the CVE numbers from the documents",
        ],
        "answer": 2,
        "explanation": "To a small embedding model all CVE numbers look alike. A keyword search finds the exact string. Running both is called <strong>hybrid search</strong>, and it is the usual answer for names, numbers and hashes.",
    },
    {
        "q": "You cut a runbook after every 60 words, without overlap. The question <em>Which event ID shows LSASS access?</em> returns a chunk that ends in the middle of the answer. What is the best repair?",
        "options": [
            "Repeat some words at each border, or cut between sentences",
            "Use a larger language model",
            "Lower the number of returned chunks",
            "Make every chunk as long as the whole runbook",
        ],
        "answer": 0,
        "explanation": "The sentence was cut, so no chunk holds the whole fact. Overlap or sentence borders keep it in one piece. A larger language model cannot read what the search did not return, and the embedding model of this lesson ignores everything after 256 tokens.",
    },
    {
        "q": "Four test questions find the right document at rank 1, rank 1, rank 2, and not in the top 5. What is the <strong>mean reciprocal rank</strong>?",
        "options": [
            "0.75",
            "0.50",
            "1.00",
            "0.63",
        ],
        "answer": 3,
        "explanation": "Take 1 divided by each rank, and 0 for the miss: 1 + 1 + 0.5 + 0 = 2.5. Divided by 4 questions this is 0.625. The value 1.00 would mean that the right document always comes first.",
    },
    {
        "q": "The assistant says that it does not have the information, but you know that the runbook contains it. Where do you look first?",
        "options": [
            "At the training data of the language model",
            "At the length limit for the answer",
            "At the chunks that the search put into the prompt",
            "At the wording of the question in the log",
        ],
        "answer": 2,
        "explanation": "The model can only use what is in the prompt. In the lab, the chunk with Sysmon Event ID 10 comes third, so a prompt with one chunk leads to exactly this answer. Repair the search or send more chunks before you change the model.",
    },
    {
        "q": "The prompt says: <em>Answer using ONLY the information in the context.</em> What does this rule <strong>not</strong> protect against?",
        "options": [
            "A false page that somebody planted in the knowledge base",
            "General advice that the model mixes in from its training",
            "A guess when the documents hold no answer",
            "An answer without a source",
        ],
        "answer": 0,
        "explanation": "The rule makes the model stay with the context, and a planted page is part of the context. So the rule even helps the attacker. Protection has to come earlier: control who adds documents, and inspect what is retrieved. The other three cases become rarer with a good prompt, but not impossible.",
    },
]

# -- Course materials mapping ------------------------------------------------

_base = "curriculum/stage4_genai/04_rag"

MATERIALS = {
    0: [("lecture", "Vector Databases", f"{_base}/0_vector_databases/lecture.md")],
    1: [("lecture", "Lecture", f"{_base}/1_chunking/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_chunking/handson.md"),
        ("solution", "Solution", f"{_base}/1_chunking/solution_chunking.py")],
    2: [("lecture", "Lecture", f"{_base}/2_retrieval/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_retrieval/handson.md"),
        ("solution", "Solution", f"{_base}/2_retrieval/solution_retrieval.py")],
    3: [("lecture", "Lecture", f"{_base}/3_rag_pipeline/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_rag_pipeline/handson.md"),
        ("solution", "Solution", f"{_base}/3_rag_pipeline/solution_rag_pipeline.py")],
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


@bp.route("/")
def index():
    return render_template("s4_04/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s4_04/step_{n:02d}.html", **base_ctx(n))
