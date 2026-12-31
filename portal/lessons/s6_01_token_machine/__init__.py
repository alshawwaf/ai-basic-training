"""
Lesson 5.1: The Token Machine
Flask Blueprint: a language model explained as a machine of tubes and knobs, in ten animated scenes.
The animation and the small model behind it are in portal/static/lecture_assets/token-machine.js.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s6_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s6_01"
LESSON_TITLE = "The Token Machine"

STEPS = [
    {"id": 0, "title": "The Rules of the Game",
     "sub": "Tokens go in, one calculation runs through every tube, and a score for every word comes out",
     "icon": "f6-board"},
    {"id": 1, "title": "Untrained",
     "sub": "The training text as a quiz, and the error that measures a bad guess",
     "icon": "f6-quiz-error"},
    {"id": 2, "title": "Feedback and Training",
     "sub": "The error goes back up the tubes and nudges every knob, round after round",
     "icon": "f6-feedback"},
    {"id": 3, "title": "Export",
     "sub": "What training leaves behind: one file with the setting of every knob",
     "icon": "f6-model-file"},
    {"id": 4, "title": "Inference and the Loop",
     "sub": "One pass and one pick for every token, until the machine picks stop",
     "icon": "f6-loop"},
    {"id": 5, "title": "Real Size",
     "sub": "The same machine with 175 billion knobs",
     "icon": "f6-real-size"},
    {"id": 6, "title": "Across GPUs",
     "sub": "Too big for one GPU: slices inside a server, blocks of layers across servers",
     "icon": "f6-gpu-slices"},
    {"id": 7, "title": "The AI Factory",
     "sub": "Many servers, two kinds of traffic, and one door on every server",
     "icon": "f6-factory-door"},
    {"id": 8, "title": "Where the Game Simplifies",
     "sub": "Six shortcuts of the picture, and the whole story in six lines",
     "icon": "f6-shortcuts"},
]

CHALLENGES = {
    0: {
        "q": "The machine gives \"mat\" 9.9% with random knobs and 53% with the right settings. The prompt and the tubes are the same in both cases. Where is the knowledge?",
        "a": "In the <strong>knob settings</strong>, and nowhere else. The tubes and the prompt did not change. A knob is a weight: it sets how much of a number its tube lets through. The same build with other settings is a different model, which is why the settings are the thing to protect.",
    },
    1: {
        "q": "On the second quiz the untrained machine is right: it picks \"sat\", and the answer is \"sat\". Has it learned anything?",
        "a": "No. With random knobs it puts \"sat\" on top in <strong>every</strong> quiz, so it has to be right once. The error tells the truth: the right word got only 29%, which is an error of 1.25, and the average over all six quizzes is 1.91. An even guess would reach 1.79.",
    },
    2: {
        "q": "In the training run the error falls fast, then stays almost flat for hundreds of rounds, then falls again. Is the flat part a sign that training is broken?",
        "a": "No. During the flat part five of six quizzes are right, and the knobs still drift a little in every round. Around round 1,130 the sixth quiz tips over, and soon after the error falls again. The average alone does not show which answer is still wrong. Before you stop a training run, look at the <strong>single cases</strong> as well.",
    },
    3: {
        "q": "A customer trains a model on confidential documents and wants to share the model file with a partner. \"The documents are not in the file\", they say. What do you answer?",
        "a": "It is true that the file holds <strong>only the settings</strong>, not the text. But the text shaped those settings, and researchers have drawn training text back out of real models by asking the right questions. So the file deserves the same protection as the documents. And whoever has the file has the model.",
    },
    4: {
        "q": "The same prompt can give two different answers. Which part of inference makes that possible, and which part is always the same?",
        "a": "The <strong>pass</strong> is always the same: locked knobs and the same prompt give the same scores. The <strong>pick</strong> can differ, because the scores act as odds and the ball does not always land on the top word. One different pick then changes every pass after it, because the picked word is now part of the context.",
    },
    5: {
        "q": "DeepSeek-V3 stores 671 billion knobs, GPT-3 stores 175 billion. Which of the two does more work for one token, and which needs more memory?",
        "a": "GPT-3 does more work: every token uses all 175 billion knobs. DeepSeek-V3 is split into expert groups and uses about <strong>37 billion</strong> for each token. DeepSeek-V3 needs more memory, because all 671 billion must be ready: the next token may need another group. When you hear a large number, ask whether it is stored or used.",
    },
    6: {
        "q": "The model is cut into slices inside one server and into blocks of layers between two servers. Why not use slices between the servers as well?",
        "a": "Because of how often the pieces have to talk. Slices trade numbers <strong>at every layer</strong>, so they need the short, direct links inside one server. Blocks hand over <strong>once per pass</strong>, and the network between servers can carry that. Every hand-over adds a delay, so the cut goes where the numbers cross least often.",
    },
    7: {
        "q": "A customer says: \"We put a firewall on every DPU, so we see all traffic of the AI factory.\" What is right about that, and what is missing?",
        "a": "It sees everything that enters or leaves a server through the DPU: prompts, answers, requests from other servers, and files from storage. It does not see the <strong>GPU-to-GPU traffic</strong>. The model's own numbers travel on the SuperNICs and never pass the DPU. So that network needs to be separate and closed. The lesson \"Protecting the AI Factory\" looks at this boundary.",
    },
    8: {
        "q": "Someone says: \"So a language model keeps one number per word, and the newest word matters most.\" Which two shortcuts of the game did they take for the real thing?",
        "a": "In a real model each token is not <strong>one number</strong> but thousands: 12,288 in GPT-3. And <strong>the newest token</strong> has no fixed advantage. Every layer works out again which tokens matter. That is attention, which you met in the lesson \"How LLMs Work\".",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "In the token machine, what is a knob?",
        "options": [
            "A token of the prompt on its way down the board",
            "A word the machine can say, with its own bin at the bottom",
            "A weight: it sets how much of a number its tube lets through",
            "One round of training with all six quizzes",
        ],
        "answer": 2,
        "explanation": "Every tube has a knob, and its setting is the tube's <strong>weight</strong>. A pass sends each number down every tube below it, scaled by the knob, and each node adds up what arrives. The toy has 108 knobs, GPT-3 has 175 billion.",
    },
    {
        "q": "What does feedback do with the error during training?",
        "options": [
            "It writes the right answer into the model file",
            "It removes the tubes that carried the wrong word",
            "It runs the same prompt a second time to check the result",
            "It tells every knob which way to turn, and by how much",
        ],
        "answer": 3,
        "explanation": "The error travels back up the tubes the calculation came down. On the way every knob gets a direction and a size, and then all knobs take <strong>one small step</strong>. Training repeats this round after round, 1,500 times for the toy.",
    },
    {
        "q": "Training is over and a customer uses the model. Which statement is true?",
        "options": [
            "The knobs turn a little with every prompt, so the model learns from its users",
            "The knobs are locked, and the machine only runs the calculation through them",
            "The training text is loaded together with the model file",
            "The errors of training are worked out again for every prompt",
        ],
        "answer": 1,
        "explanation": "<strong>Training sets the knobs, inference only runs them.</strong> The model does not learn from a prompt by itself. The operator may store prompts and use them for a later training. That is a matter of the contract, so it is a good question to ask.",
    },
    {
        "q": "The prompt is \"the cat\" and the answer is \"sat on the mat\". How many passes did the machine make?",
        "options": [
            "One pass for the whole answer",
            "Four passes, one for each word",
            "Five passes, one for each word and one that picks \"stop\"",
            "Six passes, one for each word of the sentence it was trained on",
        ],
        "answer": 2,
        "explanation": "Every token costs <strong>one pass and one pick</strong>. The picked token joins the context and the board runs again. The loop ends only when \"stop\" is picked, and that takes a pass of its own: four words out, five passes.",
    },
    {
        "q": "At 16 bits a setting, the 175 billion knobs of GPT-3 need 350 GB. One GPU holds 80 GB. What follows?",
        "options": [
            "The first 80 GB are loaded, and the rest is read from disk during a pass",
            "The settings are kept in the memory of the DPU",
            "One GPU runs the model, only more slowly",
            "The model is spread over several GPUs, which have to trade numbers in every pass",
        ],
        "answer": 3,
        "explanation": "The settings must sit in GPU memory while the model runs, so the board is cut. Every layer is <strong>sliced across the eight GPUs</strong> of a server, about 44 GB on each. The slices trade numbers at every layer. With two servers, blocks of layers hand over once per pass.",
    },
    {
        "q": "A firewall runs on the DPU of every GPU server. Which traffic does it NOT see?",
        "options": [
            "The model's own numbers on their way from GPU to GPU",
            "The prompts that arrive from users and apps",
            "The model file that is read from storage",
            "The tokens of the answer that go back to the user",
        ],
        "answer": 0,
        "explanation": "GPU-to-GPU traffic has network cards of its own, the <strong>SuperNICs</strong>, and never reaches the DPU. Everything else passes the DPU: prompts, answers and files. The firewall uses the card's own processor, so it takes no time from the GPUs.",
    },
]

_base = "curriculum/stage6_ai_factories/01_the_token_machine"

MATERIALS = {
    0: [("lecture", "Full Lecture", f"{_base}/0_rules_of_the_game/lecture.md")],
    1: [("lecture", "Full Lecture", f"{_base}/1_untrained/lecture.md")],
    2: [("lecture", "Full Lecture", f"{_base}/2_feedback_and_training/lecture.md")],
    3: [("lecture", "Full Lecture", f"{_base}/3_export/lecture.md")],
    4: [("lecture", "Full Lecture", f"{_base}/4_inference_and_the_loop/lecture.md")],
    5: [("lecture", "Full Lecture", f"{_base}/5_real_size/lecture.md")],
    6: [("lecture", "Full Lecture", f"{_base}/6_across_gpus/lecture.md")],
    7: [("lecture", "Full Lecture", f"{_base}/7_the_ai_factory/lecture.md")],
    8: [("lecture", "Full Lecture", f"{_base}/8_where_the_game_simplifies/lecture.md")],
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
    return render_template("s6_01/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s6_01/step_{n:02d}.html", **base_ctx(n))
