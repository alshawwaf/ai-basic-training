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
    {"id": 2, "title": "Vocabulary Limits",       "sub": "When words go missing",                "icon": "vocab-question"},
    {"id": 3, "title": "Embeddings",              "sub": "Words as vectors",                     "icon": "embedding-vector"},
    {"id": 4, "title": "Comparing Embeddings",    "sub": "Similar fingerprints, similar meaning","icon": "embedding-compare"},
    {"id": 5, "title": "Cosine Similarity",       "sub": "Measuring meaning",                   "icon": "cosine-angle"},
    {"id": 6, "title": "Attention",               "sub": "Which words matter to which",         "icon": "attention-arrows"},
    {"id": 7, "title": "Context Vectors",         "sub": "Attention in action",                 "icon": "context-vector"},
    {"id": 8, "title": "Pretraining",             "sub": "How the weights get made",            "icon": "loss-curve"},
    {"id": 9, "title": "Types of LLMs",           "sub": "Mixture of experts, and which model for which job", "icon": "llm-types"},
    {"id": 10, "title": "LLMs vs Classic ML",     "sub": "Different tools, different problems", "icon": "llm-vs-ml"},
]

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "What is the fundamental task that every modern Large Language Model is trained to do?",
        "options": [
            "Translate between languages",
            "Predict the next token given the previous tokens",
            "Detect malware in files",
            "Answer questions in a chatbot",
        ],
        "answer": 1,
        "explanation": "<strong>Next-token prediction</strong> is the entire game. Everything else &mdash; chat, code, summarisation &mdash; emerges from doing this one task incredibly well across trillions of tokens. The 'chat' interface is built on top: feed in the conversation so far, ask the model for the next token, repeat.",
    },
    {
        "q": "Why is text like <code>CVE-2024-1234</code> or an IP address often <strong>token-expensive</strong> for LLMs?",
        "options": [
            "Numbers cost more than letters",
            "Real BPE tokenisers split unfamiliar IDs/hashes into many subword tokens, so security text consumes more context window and costs more per API call",
            "Special characters are blocked",
            "LLMs refuse to process them",
        ],
        "answer": 1,
        "explanation": "Common English words map to single tokens, but rare/structured strings like <code>CVE-2024-1234</code>, <code>SHA256</code> hashes, IPs, and registry paths get split into many subword tokens: 7 for this CVE ID in GPT-4's tokeniser, 35 for a SHA-256 hash. <strong>Security text is token-heavy</strong> &mdash; budget for it when processing logs through LLMs.",
    },
    {
        "q": "What does an <strong>embedding</strong> represent?",
        "options": [
            "The compressed file size of a word",
            "A dense vector of numbers that captures the semantic meaning of a token, so semantically similar words have similar vectors",
            "The hash of a word",
            "A pointer to the word in a database",
        ],
        "answer": 1,
        "explanation": "An embedding is a fixed-length vector (e.g. 768 or 4096 numbers) that encodes the meaning of a token. Words with similar meanings end up with similar vectors. This is what lets cosine similarity tell you that 'malicious' and 'suspicious' are related &mdash; the model learned it from context.",
    },
    {
        "q": "When the model processes the word 'blocked' in 'the firewall blocked malicious connection', it pays more attention to 'firewall' (0.45) and 'malicious' (0.28) than to 'the' (0.03). Why?",
        "options": [
            "It's a bug in the attention mechanism",
            "Attention learns to focus on <em>informative</em> tokens and ignore noise; 'the' carries no semantic information, but 'firewall' and 'malicious' tell the model who acted and what kind of thing was acted on",
            "Longer words always get more attention",
            "Attention always focuses on the first word",
        ],
        "answer": 1,
        "explanation": "<strong>Attention</strong> is the mechanism that lets each token decide which other tokens matter for understanding it. Function words like 'the' carry almost no signal; content words like 'firewall' and 'malicious' do. This is the core innovation that made Transformers so powerful.",
    },
    {
        "q": "Why is LLM pretraining called <strong>self-supervised</strong> &mdash; what makes it different from a normal supervised learning setup?",
        "options": [
            "It runs without any training data",
            "Humans label only 1% of the corpus and the model figures out the rest",
            "The label for each example is already inside the source text &mdash; the model is trained to predict the next token, and the next token is just the word that comes next in the sentence (no human labelling needed)",
            "The model supervises itself by checking its own answers against an oracle",
        ],
        "answer": 2,
        "explanation": "Pretraining turns every position in every sentence into a free training example. The input is everything before the cut, and the label is the actual next token in the source text &mdash; <strong>no human ever wrote a label</strong>. That is why a corpus of 1 trillion tokens gives about 1 trillion training examples without any annotation cost.",
    },
    {
        "q": "DeepSeek-V3 is a <strong>mixture of experts</strong> model: 671 billion parameters, about 37 billion active for any one token. What does this save?",
        "options": [
            "Memory &mdash; only the active experts have to be loaded",
            "Training work &mdash; the router shares the tokens out evenly by itself",
            "Computation &mdash; each token uses only the few experts that the router picks, but normally all experts stay in memory",
            "Checking &mdash; an expert model does not give wrong answers",
        ],
        "answer": 2,
        "explanation": "About 5.5% of the parameters work on any one token, so each token needs <strong>less computation</strong> than in a dense model of the same total size. All the experts normally stay in memory, ready to be called. Training is harder to balance, because the router may keep choosing the same favourites. And every type of LLM can sound confident and still be wrong.",
    },
    {
        "q": "Your team has 5,000 labelled firewall logs and wants to classify them as malicious or benign. Should you use an LLM or classic ML?",
        "options": [
            "LLM &mdash; LLMs are better at everything",
            "Classic ML (Random Forest, LogReg) &mdash; structured tabular data with labels is exactly what classic ML excels at; using a large LLM for CSV classification is absurdly expensive and slower",
            "Neither &mdash; that task is impossible",
            "Both, then average them",
        ],
        "answer": 1,
        "explanation": "LLMs are for <strong>unstructured text</strong> tasks where you need understanding of natural language. For tabular structured data with labels, classic ML is faster, cheaper, more interpretable, and usually more accurate. Right tool, right job.",
    },
]


CHALLENGES = {
    0: {
        "q": "Go back to the Explore tab and type 'The attacker' in the input box — look at the predicted next tokens. Now change it to 'The password', then to 'The chef'. How do the predictions change?",
        "a": "'The attacker' gives <em>used, exploited, compromised</em>, and 'The password' gives <em>was, reset, hash</em>: the words so far decide what comes next. 'The chef' only gives filler words such as <em>the, a, was</em>, because this demo is a small keyword list without any cooking words. A real LLM has read about chefs too, so it would suggest words such as 'prepared' or 'added'. This is <strong>contextual prediction</strong>.",
    },
    1: {
        "q": "In the Explore tab, encode 'CVE-2024-1234'. How many tokens does it become? Why is this expensive?",
        "a": "With a word-level tokenizer, 'CVE-2024-1234' is a single unknown token (&lt;UNK&gt;). GPT-4's tokeniser splits it into 7 tokens: 'CVE', '-', '202', '4', '-', '123', '4'. GPT-4o needs 8. More tokens = higher API cost and more context window consumed. <strong>Security text is token-expensive</strong> because of IDs, hashes, and IPs.",
    },
    2: {
        "q": "In the Explore tab, encode 'the ransomware encrypted all files' with the 20-word vocabulary. How many words survive?",
        "a": "Only 'the' survives — 'ransomware', 'encrypted', 'all', 'files' all become &lt;UNK&gt;. <strong>4 out of 5 words lost!</strong> This is why real LLMs need 100,000+ tokens. With BPE, a rare word is broken into known subwords, so no text is lost.",
    },
    3: {
        "q": "The 4 dimensions are Threat, Network, Action (allowed or blocked), and Detection. Without looking at the numbers, predict which two dimensions are highest for the word 'scan'. Then check the Explore tab — the embedding is [0.40, 0.70, 0.50, 0.60].",
        "a": "<strong>Network (0.70)</strong> and <strong>Detection (0.60)</strong> are highest. Port scanning is a network activity used for reconnaissance, and it's something security teams actively detect. These values are written by hand for this lesson. If you predicted Threat would be highest, that's reasonable — scans are often malicious. But there are also many harmless scans (vulnerability scans, compliance scans), so Threat is set to a moderate 0.40. A real model learns its numbers from the contexts in which a word appears, and a single number has no such clear meaning.",
    },
    4: {
        "q": "In the Explore tab, look at the embeddings for 'malicious' vs 'benign'. They're about the same topic (security) but have very different vectors. Why?",
        "a": "In this toy matrix their vectors point in almost <strong>opposite directions</strong> (cosine similarity -0.908): 'malicious' has a high threat level, 'benign' a negative one. The values are written by hand to make this easy to see. <strong>In a real model opposites are not at -1.</strong> 'malicious' and 'benign' appear in the same kind of sentences, so their real vectors point partly the same way: <code>all-MiniLM-L6-v2</code> gives them 0.40.",
    },
    5: {
        "q": "Look at the similarity matrix in the Explore tab. Which pair has the highest similarity? Which has the lowest? Does this match your security intuition?",
        "a": "Highest: <strong>network ↔ traffic</strong> (0.999), and among the threat words <strong>malicious ↔ suspicious</strong> (0.995). Lowest: <strong>malicious ↔ benign</strong> (-0.908). A security analyst would group the words the same way, because the toy values were written for that. In a real model related words also score higher than unrelated ones, but rarely close to 1, and opposites do not reach -1.",
    },
    6: {
        "q": "In the Explore tab, when processing 'blocked', the model attends to 'firewall' (0.45) and 'malicious' (0.28). Why not 'the' (0.03)?",
        "a": "'the' carries almost no semantic information — it's a function word. 'firewall' tells the model <strong>who</strong> blocked and 'malicious' tells it <strong>what kind</strong> of thing was blocked. Attention learns to focus on <strong>informative tokens</strong> and ignore noise.",
    },
    7: {
        "q": "In the Explore tab, the context vector for 'blocked' is a weighted mix of all word vectors. What would happen if all attention weights were equal (0.20 each)?",
        "a": "The context vector would be a simple <strong>average</strong> of all word vectors — treating 'the' as equally important as 'firewall'. This is what bag-of-words models do. Attention is better because it <strong>selectively focuses</strong> on the relevant words.",
    },
    8: {
        "q": "In the Explore tab, drag the slider from 0 to 1 trillion tokens. The architecture never changes — only the values of the weights. So where do reasoning, world knowledge, and coding ability actually come from?",
        "a": "They are <strong>emergent side-effects</strong> of getting good at one thing: predicting the next token. To predict the next token <em>well</em>, the model has to implicitly know who Marie Curie was, what TCP port 443 is for, and how a SQL injection works — because all of those facts shaped the next-token statistics in the training corpus. Nothing was explicitly programmed in. The weights just slowly absorbed the structure of human language, prediction after prediction, across trillions of tokens.",
    },
    9: {
        "q": "In the Explore tab, send the token '443' through the router in layer 1, then in layer 2. Two experts work and six are idle each time. Could you save memory by loading only the experts that work on your topic?",
        "a": "No. The router chooses again <strong>for every token, in many layers</strong>, so one sentence may visit many combinations of experts, and normally all of them have to be in memory. There is also no 'network expert' to keep: experts are small networks that divide the work among themselves during training, and the split may follow patterns such as punctuation or code. A mixture of experts saves <strong>computation, not memory</strong>. If memory is your limit, look at a small model.",
    },
    10: {
        "q": "Your team has 5,000 labelled firewall logs and wants to build a classifier. Should they use an LLM or classic ML?",
        "a": "<strong>Classic ML</strong> (Random Forest, LogReg). Structured tabular data with labels is exactly what classic ML excels at. LLMs are for unstructured text. Using a large LLM to classify CSV rows is like using a helicopter to cross the street — technically possible, absurdly expensive.",
    },
}


# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage4_genai/01_how_llms_work"

MATERIALS = {
    0: [("lecture", "Next-Token Prediction", f"{_base}/0_next_token_prediction/lecture.md")],
    1: [("lecture", "Tokenisation", f"{_base}/1_tokenisation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_tokenisation/handson.md"),
        ("solution", "Solution", f"{_base}/1_tokenisation/solution_tokenisation.py")],
    2: [("lecture", "Tokenisation", f"{_base}/1_tokenisation/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_tokenisation/handson.md"),
        ("solution", "Solution", f"{_base}/1_tokenisation/solution_tokenisation.py")],
    3: [("lecture", "Embeddings", f"{_base}/2_embeddings/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_embeddings/handson.md"),
        ("solution", "Solution", f"{_base}/2_embeddings/solution_embeddings.py")],
    4: [("lecture", "Embeddings", f"{_base}/2_embeddings/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_embeddings/handson.md"),
        ("solution", "Solution", f"{_base}/2_embeddings/solution_embeddings.py")],
    5: [("lecture", "Embeddings", f"{_base}/2_embeddings/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_embeddings/handson.md"),
        ("solution", "Solution", f"{_base}/2_embeddings/solution_embeddings.py")],
    6: [("lecture", "Attention", f"{_base}/3_attention/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_attention/handson.md"),
        ("solution", "Solution", f"{_base}/3_attention/solution_attention.py")],
    7: [("lecture", "Attention", f"{_base}/3_attention/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_attention/handson.md"),
        ("solution", "Solution", f"{_base}/3_attention/solution_attention.py")],
    8: [("lecture", "Pretraining", f"{_base}/4_pretraining/lecture.md")],
    9: [("lecture", "Types of LLMs", f"{_base}/6_types_of_llms/lecture.md")],
    10: [("lecture", "LLMs vs Classic ML", f"{_base}/5_llms_vs_classic_ml/lecture.md")],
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
        ctx["dim_labels"] = ["Threat", "Network", "Action", "Detection"]

    elif n == 5:
        ctx["words"] = WORDS
        ctx["embeddings"] = EMBEDDING_MATRIX
        ctx["sim_matrix"] = SIM_MATRIX

    elif n in (6, 7):
        ctx["attn_sentence"] = ATTENTION_SENTENCE
        ctx["attn_weights"] = ATTENTION_WEIGHTS
        ctx["embeddings"] = EMBEDDING_MATRIX
        ctx["vocab"] = VOCAB

    return render_template(f"s4_01/step_{n:02d}.html", **ctx)
