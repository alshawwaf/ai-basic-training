"""
Lesson 4.1 — How LLMs Work
Flask Blueprint — interactive exploration of tokenisation, embeddings, and attention.
All computation is client-side (JavaScript) — no heavy ML dependencies.
"""

import numpy as np
from flask import Blueprint, render_template, jsonify

bp = Blueprint(
    "s4_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s4_01"
LESSON_TITLE = "How LLMs Work"

# ── Toy vocabulary (20 security-themed tokens) ────────────────────────────

WORDS = [
    "<UNK>", "the", "network", "connection", "is", "suspicious",
    "malicious", "benign", "port", "scan", "firewall",
    "blocked", "allowed", "traffic", "alert", "endpoint",
    "detected", "attack", "normal", "<EOS>",
]
VOCAB = {w: i for i, w in enumerate(WORDS)}

# ── Embedding matrix (20 tokens x 4 dims) ────────────────────────────────
# Written by hand, the same values as in the lab (solution_embeddings.py).
# dim 0 ~ threat level, dim 1 ~ network-related, dim 2 ~ allowed or blocked, dim 3 ~ detection

EMBEDDING_MATRIX = [
    [ 0.00,  0.00,  0.00,  0.00],   #  0: <UNK>
    [-0.06, -0.01, -0.01,  0.07],   #  1: the
    [ 0.20,  0.90,  0.10,  0.30],   #  2: network
    [ 0.15,  0.85,  0.20,  0.20],   #  3: connection
    [-0.05, -0.01, -0.01,  0.06],   #  4: is
    [ 0.85,  0.30, -0.40,  0.70],   #  5: suspicious
    [ 0.90,  0.25, -0.50,  0.65],   #  6: malicious
    [-0.70,  0.10,  0.60, -0.30],   #  7: benign
    [ 0.10,  0.80,  0.30,  0.20],   #  8: port
    [ 0.40,  0.70,  0.50,  0.60],   #  9: scan
    [ 0.05,  0.85, -0.20,  0.40],   # 10: firewall
    [ 0.10,  0.50, -0.60,  0.30],   # 11: blocked
    [-0.10,  0.50,  0.60, -0.10],   # 12: allowed
    [ 0.15,  0.80,  0.10,  0.25],   # 13: traffic
    [ 0.60,  0.40,  0.20,  0.85],   # 14: alert
    [ 0.30,  0.50,  0.10,  0.50],   # 15: endpoint
    [ 0.50,  0.30,  0.40,  0.80],   # 16: detected
    [ 0.95,  0.40, -0.30,  0.50],   # 17: attack
    [-0.50,  0.20,  0.50, -0.20],   # 18: normal
    [ 0.00,  0.00,  0.00,  0.00],   # 19: <EOS>
]

DIM_LABELS = ["Threat", "Network", "Action", "Detection"]

# Pre-compute cosine similarity matrix
emb = np.array(EMBEDDING_MATRIX, dtype=np.float32)
norms = np.linalg.norm(emb, axis=1, keepdims=True)
norms[norms == 0] = 1e-8
normed = emb / norms
SIM_MATRIX = (normed @ normed.T).tolist()

# ── Attention example ─────────────────────────────────────────────────────

ATTENTION_SENTENCE = ["the", "firewall", "blocked", "malicious", "connection"]
ATTENTION_WEIGHTS = [
    [0.80, 0.10, 0.05, 0.03, 0.02],
    [0.15, 0.65, 0.10, 0.05, 0.05],
    [0.03, 0.45, 0.00, 0.28, 0.24],
    [0.02, 0.08, 0.12, 0.70, 0.08],
    [0.04, 0.12, 0.30, 0.25, 0.29],
]

# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "Next-Token Prediction",  "sub": "The core idea behind every LLM",       "icon": "next-token"},
    {"id": 1, "title": "Tokenisation",           "sub": "Text to numbers",                      "icon": "tokenize"},
    {"id": 2, "title": "Vocabulary Limits",      "sub": "Rare words, and what they cost",       "icon": "vocab-question"},
    {"id": 3, "title": "Embeddings",             "sub": "Words as rows of numbers",             "icon": "embedding-vector"},
    {"id": 4, "title": "Comparing Embeddings",   "sub": "Cosine similarity: one score for two words", "icon": "embedding-compare"},
    {"id": 5, "title": "Attention",              "sub": "Which words matter to which",          "icon": "attention-arrows"},
    {"id": 6, "title": "Context Vectors",        "sub": "How a word takes in its surroundings", "icon": "context-vector"},
    {"id": 7, "title": "Pretraining",            "sub": "Where the weights come from",          "icon": "loss-curve"},
    {"id": 8, "title": "Types of LLMs",          "sub": "Mixture of experts, and which model for which job", "icon": "llm-types"},
    {"id": 9, "title": "LLMs vs Classic ML",     "sub": "Different tools, different problems",  "icon": "llm-vs-ml"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "You send a page of firewall logs and a page of prose to the same LLM. Both have the same number of characters. Which one costs more?",
        "options": [
            "The logs, because addresses, IDs and hashes break into many short tokens",
            "The prose, because it contains more different words",
            "Both cost the same, because the price depends on the characters",
            "The logs, because every number is an unknown token",
        ],
        "answer": 0,
        "explanation": "APIs charge for each token. Plain English needs about one token for four characters. A log line of 84 characters needed 40 tokens in our test, about one for two characters. Nothing is unknown: a subword tokeniser keeps every character, but it needs more pieces for them.",
    },
    {
        "q": "A search tool compares embeddings. It gives \"the attack was blocked\" and \"the attack was not blocked\" a similarity of 0.97. What does this tell you?",
        "options": [
            "The two sentences say the same thing",
            "The tool is broken, because opposites must score -1",
            "Both sentences are about the same topic, but they may say opposite things",
            "97% of the words are the same",
        ],
        "answer": 2,
        "explanation": "Cosine similarity compares the direction of two vectors. Texts about the same topic point in a similar direction, even when they contradict each other. So use the score to find candidates, and let a rule, a classifier or a person decide.",
    },
    {
        "q": "\"Kill the process\" and \"the storm may kill the crops\" both start with the same embedding for \"kill\". How can an LLM still tell them apart?",
        "options": [
            "The vocabulary holds one entry for each meaning",
            "Attention mixes the vectors of the other words into \"kill\", so each sentence gives it a different vector",
            "The tokeniser gives the word two different IDs",
            "The model looks the word up in a dictionary",
        ],
        "answer": 1,
        "explanation": "The table of embeddings has only one row for the word. Attention then builds a context vector: a weighted mix of the words around it. In a real model the two versions of \"kill\" had a similarity of only 0.63 after the last layer.",
    },
    {
        "q": "Pretraining needs trillions of examples with a right answer. Who writes those answers?",
        "options": [
            "Experts who label each sentence",
            "A second, larger model",
            "Users who rate the answers of the model",
            "Nobody: the right answer is the next token of the text itself",
        ],
        "answer": 3,
        "explanation": "Cut a text at any point, and the token that follows is the right answer. This is called self-supervised learning. A corpus of one trillion tokens gives about one trillion exercises without any labelling. People come in later, during fine-tuning and human feedback.",
    },
    {
        "q": "DeepSeek-V3 is a mixture of experts with 671 billion parameters. About 37 billion of them work on any one token. What does this save?",
        "options": [
            "Memory, because only the active experts have to be loaded",
            "Computation, while normally all the experts stay in memory",
            "Training, because the router shares out the work evenly by itself",
            "Checking, because experts do not give wrong answers",
        ],
        "answer": 1,
        "explanation": "Only 5.5% of the parameters work on a token, so each token needs less computation than in a dense model of the same size. But the next token may need any of the other experts, so all of them normally stay in memory. And every type of LLM can be wrong.",
    },
    {
        "q": "A gateway writes 10,000 log lines per second. The customer wants every line checked, and a clear explanation of the suspicious ones. What do you suggest?",
        "options": [
            "A classifier or rules check every line, and an LLM explains the few that remain",
            "An LLM reads every line, because it understands them best",
            "A classifier does both, because LLMs cannot read logs",
            "An LLM checks a random tenth of the lines",
        ],
        "answer": 0,
        "explanation": "A classifier needs microseconds for a line, an LLM needs seconds and charges for each token. So the fast tool sees all the traffic, and the LLM does what it is good at: it reads the few cases that remain and explains them in plain language.",
    },
]


CHALLENGES = {
    0: {
        "q": "Try the start \"the attacker\" three times with the most likely word, then three times with weighted dice. Which way gives the same text every time, and what does this mean when you test an AI tool?",
        "a": "The most likely word always gives the <strong>same text</strong>. The dice give a different one in most runs, because a word with 25% is chosen in about one case out of four. The model did not change, only the choice did. Many chat programs roll such dice, so <strong>one good test run proves little</strong>. Ask the same question several times before you judge a tool.",
    },
    1: {
        "q": "Type \"the attack was blocked\" in the Explore part. Which word is lost? Then think of an alert in which such a loss would change the meaning.",
        "a": "The word \"was\" is not among the 20 tokens, so it becomes <code>&lt;UNK&gt;</code> with the ID 0. Here the meaning survives. In \"the attack was not blocked\" it does not: \"was\" and \"not\" both turn into 0, and the model can no longer see <strong>the one word that turns the message round</strong>. Real tokenisers avoid this, because they build every word from known pieces.",
    },
    2: {
        "q": "A customer wants to send a whole day of firewall logs, 200,000 lines, to an LLM with a window of one million tokens. Does it fit? What do you suggest?",
        "a": "No. At about 40 tokens for each line, the log needs <strong>8 million tokens</strong>, eight times the window. Cutting it into eight requests would work, but no request sees the whole day, and the customer pays for every line. It is better to <strong>filter first</strong>: rules or a classifier choose the few hundred lines that matter, and the LLM reads only those.",
    },
    3: {
        "q": "The four numbers stand for Threat, Network, Action and Detection. Which two would you expect to be highest for the word \"scan\"? Decide first, then select the word in the Explore part.",
        "a": "<strong>Network (0.70)</strong> and <strong>Detection (0.60)</strong> are highest. A port scan happens on the network, and security teams look for it. Threat is only 0.40, because many scans are harmless, such as those of your own vulnerability scanner. We wrote these values by hand. A real model learns its numbers from sentences, and no single number has such a clear meaning.",
    },
    4: {
        "q": "In the toy table \"malicious\" and \"benign\" score -0.91. A real model gives them +0.40. Why does the real model place two opposites so near each other?",
        "a": "A real model learns from <strong>the sentences around a word</strong>. \"The file is malicious\" and \"the file is benign\" are the same sentence with one word changed, so the two words get partly similar rows. The score says that they belong to the same topic, not that they mean the same. That is why you should never allow or block anything on similarity alone.",
    },
    5: {
        "q": "Select \"firewall\" in the Explore part, then switch to the model that writes and cannot look ahead. What happens to the weights of \"blocked\", \"malicious\" and \"connection\", and why?",
        "a": "They drop to <strong>0</strong>. A model that writes text has not produced these words yet, so there is nothing to look at. The budget must still add up to 1, so \"the\" and \"firewall\" share it: 0.19 and 0.81. Models that only read a finished text can look in both directions. GPT-style models cannot.",
    },
    6: {
        "q": "Set all five weights equal in the Explore part. The Threat value of \"blocked\" falls from 0.31 to 0.23. What is lost when every word counts the same?",
        "a": "The mix becomes a plain <strong>average</strong>. \"the\" now counts as much as \"firewall\" and \"malicious\", so the signal is thinned out. In a sentence of 50 words it would almost disappear. Attention avoids this: it gives <strong>most of the weight to the few words that matter</strong>, and it chooses them again for every word and every sentence.",
    },
    7: {
        "q": "In the Explore part you train on one sentence, and after some steps the right token has more than 90%. Why would it be a bad idea to train a real model on a few sentences until its loss is almost 0?",
        "a": "It would only <strong>learn these sentences by heart</strong>. After \"the firewall blocked the\", many words are sensible: connection, traffic, attack. A model that gives \"malicious\" almost 100% has lost that variety. This is overfitting, as you know it from the earlier stages. Real pretraining uses trillions of different tokens, and its loss stays well above 0, because language always leaves a choice.",
    },
    8: {
        "q": "Send the token \"443\" through layer 1, then through layer 2. Two experts work and six are idle each time. Could you save memory by loading only the experts that work on your topic?",
        "a": "No. The router chooses again <strong>for every token and in many layers</strong>, so one sentence can visit many different experts, and normally all of them have to be in memory. There is also no \"network expert\" to keep, because the experts divide the work by patterns in the text, not by subject. A mixture of experts saves <strong>computation, not memory</strong>. If memory is your limit, look at a small model.",
    },
    9: {
        "q": "A customer asks: \"Your competitor says that an LLM checks every connection. Why does your product not do that?\" What do you answer in three sentences?",
        "a": "For example: \"A gateway sees thousands of connections every second, and each one needs a verdict in milliseconds. <strong>A trained classifier does that; an LLM needs seconds</strong> and is paid by token. We use language models where text has to be read or explained, for example to summarise an incident for your analysts.\" Then ask back how many connections per second that LLM really sees, and what its detection rate and false alarms are.",
    },
}


# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage4_genai/01_how_llms_work"

MATERIALS = {
    0: [("lecture", "Next-Token Prediction", f"{_base}/0_next_token_prediction/lecture.md")],
    1: [("lecture", "Tokenisation", f"{_base}/1_tokenisation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_tokenisation/handson.md"),
        ("solution", "Solution", f"{_base}/1_tokenisation/solution_tokenisation.py")],
    2: [("lecture", "Vocabulary Limits", f"{_base}/1_tokenisation/vocabulary_limits/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_tokenisation/vocabulary_limits/handson.md"),
        ("solution", "Solution", f"{_base}/1_tokenisation/solution_tokenisation.py")],
    3: [("lecture", "Embeddings", f"{_base}/2_embeddings/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_embeddings/handson.md"),
        ("solution", "Solution", f"{_base}/2_embeddings/solution_embeddings.py")],
    4: [("lecture", "Comparing Embeddings", f"{_base}/2_embeddings/comparing_embeddings/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_embeddings/comparing_embeddings/handson.md"),
        ("solution", "Solution", f"{_base}/2_embeddings/solution_embeddings.py")],
    5: [("lecture", "Attention", f"{_base}/3_attention/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_attention/handson.md"),
        ("solution", "Solution", f"{_base}/3_attention/solution_attention.py")],
    6: [("lecture", "Context Vectors", f"{_base}/3_attention/context_vectors/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_attention/context_vectors/handson.md"),
        ("solution", "Solution", f"{_base}/3_attention/solution_attention.py")],
    7: [("lecture", "Pretraining", f"{_base}/4_pretraining/lecture.md")],
    8: [("lecture", "Types of LLMs", f"{_base}/6_types_of_llms/lecture.md")],
    9: [("lecture", "LLMs vs Classic ML", f"{_base}/5_llms_vs_classic_ml/lecture.md")],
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
    return render_template("s4_01/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404

    ctx = base_ctx(n)

    if n in (1, 2):
        ctx["vocab"] = VOCAB
        ctx["words"] = WORDS

    elif n in (3, 4):
        ctx["words"] = WORDS
        ctx["embeddings"] = EMBEDDING_MATRIX
        ctx["dim_labels"] = DIM_LABELS
        ctx["sim_matrix"] = SIM_MATRIX

    elif n in (5, 6):
        ctx["attn_sentence"] = ATTENTION_SENTENCE
        ctx["attn_weights"] = ATTENTION_WEIGHTS
        ctx["embeddings"] = EMBEDDING_MATRIX
        ctx["vocab"] = VOCAB
        ctx["dim_labels"] = DIM_LABELS

    return render_template(f"s4_01/step_{n:02d}.html", **ctx)
