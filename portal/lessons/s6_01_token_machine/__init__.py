"""
Lesson 6.1 — The Token Machine
Flask Blueprint: a language model explained as a machine of tubes and knobs, in ten animated stages.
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
     "sub": "Six shortcuts of the picture, the story in six lines, and the sources",
     "icon": "f6-shortcuts"},
]

CHALLENGES = {
    0: {
        "q": "The machine gives \"mat\" 53% after the knobs are set right, and 10% with random knobs. The prompt and the tubes are the same in both cases. Where is the knowledge?",
        "a": "In the <strong>knob settings</strong>, and nowhere else. The tubes (the build of the machine) and the prompt did not change. A knob is a weight: it sets how much of a number its tube lets through. The same build with other settings is a different model.",
    },
    1: {
        "q": "On the second quiz the untrained machine is right: it picks \"sat\" and the answer is \"sat\". Has it learned anything?",
        "a": "No. With random knobs it picks \"sat\" on <strong>every</strong> quiz, so once it is right by luck. Look at the error, not at one right answer: the right word got less than 29%, so the error for that quiz is still 1.25, and the average over the six quizzes is 1.91.",
    },
    2: {
        "q": "In the hands-on part the error falls fast, then stays almost flat for hundreds of rounds, then falls again. Is the flat part a sign that training is broken?",
        "a": "No. The film says it too: the line falls steadily, levels off for many rounds, then drops again. During the flat part five of the six quizzes are right and the knobs still drift a little each round. Around round 1,130 the sixth quiz comes right, and from about round 1,300 the error falls again. A flat stretch is normal in training. Stopping in the middle of it would leave one quiz wrong.",
    },
    3: {
        "q": "A company trains a model on confidential text and gives you the model file. Is the text in the file?",
        "a": "The file holds <strong>only the setting of every knob</strong>: the text, the errors and the feedback are not written into it. But the settings were shaped by that text, and step 9 says where the game simplifies: in a real model what was learned is spread over billions of knobs. So the file is not a copy of the text, and it is still worth protecting: whoever has the file has the model.",
    },
    4: {
        "q": "The same prompt can give two different answers. Which part of inference makes that possible, and which part is always the same?",
        "a": "The <strong>pass</strong> is always the same: locked knobs and the same prompt give the same scores. The <strong>pick</strong> is where it can differ: the scores act as odds, a ball is dropped, and it does not always land on the top word. One pass and one pick for every token.",
    },
    5: {
        "q": "DeepSeek-V3 stores 671 billion knobs and GPT-3 stores 175 billion. Which of the two does more work for one token?",
        "a": "GPT-3. In GPT-3 one token means one pass through all of it: about one multiply-and-add for each of the 175 billion knobs. DeepSeek-V3 is split into expert groups and uses about <strong>37 billion</strong> knobs for each token. It stores more and calculates less per token. Storing is the price: all 671 billion still have to sit in memory.",
    },
    6: {
        "q": "The model is cut into slices inside one server and into blocks of layers across two servers. Why is it not cut into slices across the two servers as well?",
        "a": "Because of how often the pieces have to trade numbers. Slices of one layer trade numbers <strong>at every layer</strong>, so they sit where the links are direct: between the GPUs of one server. Blocks of layers (1 to 48 here, 49 to 96 there) hand over only <strong>once per pass</strong>, so that hand-over can go over the cluster network between the servers. Every hop costs time, so the cut between servers is made where the numbers cross least often.",
    },
    7: {
        "q": "A firewall on the DPU checks north-south traffic and costs no GPU time. What does it not see?",
        "a": "The <strong>east-west</strong> traffic: the model's own numbers moving from GPU to GPU. In the picture that traffic runs on the eight SuperNICs of each server, not through the DPU. The DPU is the door for everything else: prompts in, tokens out, and data from storage. Lesson 6.3 looks at this boundary in detail.",
    },
    8: {
        "q": "Someone says: \"So a language model keeps one number per word and the newest word matters most.\" Which two shortcuts of the game did they take for the real thing?",
        "a": "Two of the six. In the game each token is <strong>one number</strong>; in a real model it is thousands of numbers (12,288 in GPT-3). In the game <strong>the newest token counts most</strong>; in a real model every layer works out which tokens matter. That is called attention, and lesson 4.1 shows it.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "In the token machine, what is a knob?",
        "options": [
            "A token of the prompt on its way down the board",
            "A word the machine can say next, with its own bin at the bottom",
            "A weight: it sets how much of a number its tube lets through",
            "One round of training with all six quizzes",
        ],
        "answer": 2,
        "explanation": "Every tube has a knob, and the knob's setting is that tube's <strong>weight</strong>. A pass sends each number down every tube below it, scaled by the knob, and each node adds up what arrives. The toy has 108 knobs; GPT-3 has 175 billion.",
    },
    {
        "q": "With random knobs the machine gives the right word \"cat\" a score of 17%. Its error for that quiz is 1.76. What does a big error mean?",
        "options": [
            "The right word got a small score",
            "The machine took a long time to answer",
            "The prompt was too long",
            "The machine picked a word that is not in its list",
        ],
        "answer": 0,
        "explanation": "The error measures how little the <strong>right</strong> word got. A score near 100% gives an error near 0; a small score gives a big error. It does not matter for the error which wrong word the machine preferred.",
    },
    {
        "q": "What does feedback do with the error?",
        "options": [
            "It adds the right answer to the model file",
            "It deletes the tubes that carried the wrong word",
            "It sends the prompt through the machine a second time with the same knobs, to check the result",
            "It carries the error back up the tubes and tells every knob which way to turn",
        ],
        "answer": 3,
        "explanation": "The error travels back up the tubes the calculation came down. On the way each knob learns in which direction to turn, and every knob takes <strong>one small step</strong>. Training repeats this for every quiz in the text, round after round: 1,500 rounds for the toy.",
    },
    {
        "q": "Training is over and the settings are exported. Which statement is true at inference?",
        "options": [
            "The knobs keep turning a little with every prompt, so the model learns from its users",
            "The knobs are locked: the machine only runs the calculation through them",
            "The training text is loaded together with the file",
            "The errors of training are replayed for every prompt",
        ],
        "answer": 1,
        "explanation": "This is the turning point of the story: <strong>training sets the knobs, inference only runs them</strong>. The file holds the setting of every knob and nothing else. A blank machine of the same build loads it, the knobs lock, and one file can be copied into any number of machines.",
    },
    {
        "q": "The prompt is \"the cat\" and the answer is \"sat on the mat\". How many passes did the machine make?",
        "options": [
            "One pass for the whole answer",
            "Four passes, one for each word",
            "Five passes: one for each of the four words and one that picks stop",
            "Six passes, one for each word of the sentence the machine was trained on",
        ],
        "answer": 2,
        "explanation": "Every token costs <strong>one pass and one pick</strong>. The picked token joins the context and the board runs again. The loop ends only when \"stop\" is picked, and that takes a pass of its own: four words out, five passes in total.",
    },
    {
        "q": "At 16 bits a setting, GPT-3's 175 billion knobs need 350 GB. One GPU holds 80 GB. What follows?",
        "options": [
            "The model is rounded until it fits one GPU",
            "Only the first 80 GB are loaded, and the rest is read from the disk whenever a pass needs it",
            "The settings are kept on the DPU instead",
            "The model is cut up and spread over several GPUs, which then have to trade numbers",
        ],
        "answer": 3,
        "explanation": "The settings must sit in GPU memory while the model runs, so the board is cut: every layer is <strong>sliced across the eight GPUs</strong> of one server (44 GB apiece), and with two servers the stack of layers is cut into blocks. The pieces trade numbers at every layer inside a server and once per pass between servers. That traffic is the east-west traffic of an AI factory.",
    },
]

_base = "curriculum/stage6_ai_factories/01_the_token_machine"

MATERIALS = {n: [("lecture", "Full Lecture", f"{_base}/README.md")] for n in range(len(STEPS))}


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
