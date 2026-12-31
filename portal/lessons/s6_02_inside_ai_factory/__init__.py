"""
Lesson 5.2 — Inside the AI Factory
Flask Blueprint: from the power plant to the answer, and what a token costs.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s6_02",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s6_02"
LESSON_TITLE = "Inside the AI Factory"

STEPS = [
    {"id": 0, "title": "Why Answers Need Racks",
     "sub": "Search looks an answer up, a model makes it, and the machine had to grow",
     "icon": "f6-four-machines"},
    {"id": 1, "title": "The Factory in Ten Floors",
     "sub": "Electricity comes in at the bottom, tokens leave at the top",
     "icon": "f6-ten-floors"},
    {"id": 2, "title": "The Bill and the Power",
     "sub": "What a gigawatt buys, and why the grid makes everybody wait",
     "icon": "f6-power-bill"},
    {"id": 3, "title": "The Rack and Its Wires",
     "sub": "Six networks, two network cards, and what travels on each",
     "icon": "f6-rack-wires"},
    {"id": 4, "title": "One Question, Ten Steps",
     "sub": "From your keyboard to the GPU and back, and who handles each step",
     "icon": "f6-ten-steps"},
    {"id": 5, "title": "Prefill, Decode, Two Caches",
     "sub": "Read in parallel, write in series, and remember for a few minutes",
     "icon": "f6-prefill-decode"},
    {"id": 6, "title": "What a Token Costs",
     "sub": "Five kinds of tokens, a cache, and why agents use so many",
     "icon": "f6-token-bill"},
]

CHALLENGES = {
    0: {
        "q": "Two colleagues ask the same model the same question one minute apart. A search engine would serve the second one almost for free. Why can the model not do the same?",
        "a": "The search engine did its expensive work once, when it built the index. The model has no finished page to hand out. It <strong>runs once for every token</strong> of every answer, so the second answer is a new production run. A prompt cache can save the reading of the same question, but not the writing of the answer.",
    },
    1: {
        "q": "A factory delivers fewer tokens than planned, but all GPUs report that they are healthy. Which floors could be the bottleneck?",
        "a": "Almost any other floor, and that is the point. <strong>Software</strong> may form small batches. <strong>Networking</strong> may let chips wait for each other. <strong>Storage</strong> may deliver the weights slowly. <strong>Cooling</strong> or <strong>power</strong> may limit how hard the GPUs can run. So first ask for a measurement from each floor, and who runs it.",
    },
    2: {
        "q": "A customer plans to replace 20 traditional racks with one Vera Rubin NVL72 and says: \"Good, that frees a lot of floor space.\" What do you ask?",
        "a": "Ask about <strong>power and cooling</strong>, not floor space. Twenty old racks draw 100 to 200 kW together (20 &times; 5 to 10 kW). SemiAnalysis estimates the new cabinet alone at 180 to 220 kW, and it needs liquid cooling. The room may be large enough and still not be able to run it. If the site needs a bigger grid connection, that can take years.",
    },
    3: {
        "q": "A customer wants to see every byte that moves between the GPUs of one tenant and the GPUs of another. Can a control on the DPU show this?",
        "a": "No. Data between GPUs travels on <strong>NVLink</strong> inside the rack or on the <strong>scale-out fabric</strong> between racks. Neither crosses the DPU. A control on the DPU sees what crosses that card: users, storage and in-band management. The separation of tenants on the GPU networks must come from the provider's design of those networks.",
    },
    4: {
        "q": "A customer's gateway limits each key to 60 requests per minute. Why is this a weak protection for an AI service, and what would you add?",
        "a": "Because the work is in the <strong>tokens</strong>, not in the requests. Sixty short questions are little work. Sixty requests with 200,000 tokens each are 12 million tokens. An AI gateway therefore limits <strong>tokens per minute</strong> for each key, and it can count the tokens of a prompt before the prompt reaches a model. Add a spending cap, and an alert for many tiny requests: that is how thieves test stolen keys.",
    },
    5: {
        "q": "An engineer adds the current time to the first line of the system prompt. The next day the service is slower and more expensive. What happened?",
        "a": "The prompt cache works only when the next request starts with <strong>exactly the same tokens</strong>. The time changes with each request, and it stands at the very start, so nothing after it matches any more. Every request is now a <strong>miss</strong>, and the whole history is prefilled again at the full input price. Put changing parts at the end of the prompt.",
    },
    6: {
        "q": "A manager sees 2 billion tokens on the report of one developer and wants to block the coding agent. What would you show first?",
        "a": "Show the <strong>kinds of tokens</strong>, not only the total. In our example with 100 requests, 97.8% of the tokens are cache reads, the cheapest kind, and all 16.9 million tokens come to about 5.89 dollars at the list prices of Claude Opus 5.5. Then look at what saves money: keep the start of the prompt stable, avoid pauses longer than the life of the cache, and cut steps and output. Block the agent only if the number of requests for a task makes no sense.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "You send a very long prompt and wait before the first word appears. Which phase sets this waiting time?",
        "options": [
            "Decode, because it writes the tokens of the answer",
            "The network, because a long prompt takes long to travel",
            "Prefill, because the model reads the whole prompt before it writes the first token",
            "The meter, because it has to count every token of the prompt before the answer may start",
        ],
        "answer": 2,
        "explanation": "<strong>Prefill</strong> reads the whole prompt in one parallel pass and grows with the length of the prompt. When it is finished, the first token comes out. Decode then writes one token per pass, which is why output costs more than input. The network adds only milliseconds: about 10 to 21 for the way to a building 1,000 kilometres away and back.",
    },
    {
        "q": "A firewall runs on the DPU of a GPU server. Which traffic can it see?",
        "options": [
            "Requests of users, storage traffic and in-band management",
            "Everything that enters or leaves the server, on all six networks",
            "Only the data that GPUs exchange over NVLink",
            "The scale-out fabric between racks, because the SuperNIC is part of the DPU",
        ],
        "answer": 0,
        "explanation": "A control on a card sees only what crosses that card. The front-end, storage and in-band management networks cross the DPU. NVLink, the scale-out fabric and the port of the hardware controller (BMC) do not. The SuperNIC is a card of its own: it belongs to the GPUs.",
    },
    {
        "q": "In our example of an agent task with 100 requests, 97.8% of the tokens are cache reads. What share of the dollars are they, and why?",
        "options": [
            "Also about 98%, because every token has the same price whatever its kind",
            "Close to 0%, because reading from the cache is free",
            "About 91%, because this is what the cache saved",
            "About 56%, because a cache read is the cheapest kind of token",
        ],
        "answer": 3,
        "explanation": "Tokens are not dollars. A cache read costs $0.20 for a million tokens on Claude Opus 5.5 (list price, December 2026), an output token $20. So 97.8% of the tokens make 56% of the bill, while output, 0.3% of the tokens, makes 17%. The 91% is another number: how much smaller the bill is than without a cache.",
    },
    {
        "q": "A company has money and orders everything for a new AI factory today. What will it most likely wait for the longest?",
        "options": [
            "The GPUs, because only one company designs most of them",
            "The connection to the power grid",
            "The network cards, because every server needs several",
            "The cooling, because it is the largest line of the bill",
        ],
        "answer": 1,
        "explanation": "Chips arrive in months. A grid connection of 100 megawatts takes about 4 years on average in the United States and about 7 in Northern Virginia (JLL figures, 2026). This is why buyers restart reactors, sign for nuclear power or make electricity on site. Cooling is only about 4% of the bill.",
    },
    {
        "q": "The API gateway stands at the front door of the factory. What does it mainly count to limit and to bill a customer?",
        "options": [
            "Open network connections",
            "Seconds of GPU time",
            "Tokens",
            "Megabytes of text",
        ],
        "answer": 2,
        "explanation": "The gateway limits <strong>tokens per minute</strong> and answers HTTP 429 when a customer goes over. For the bill it meters input, cache, output and thinking tokens. A limit on requests alone says little, because one request can carry ten tokens or two hundred thousand.",
    },
    {
        "q": "Why does an agent use many more tokens for a task than a chat?",
        "options": [
            "It works in many round trips and sends the whole context again each time",
            "It trains the model again during the task",
            "Its tokenizer cuts the text into smaller pieces",
            "It must send its tokens over NVLink and over the scale-out fabric, and each network is billed",
        ],
        "answer": 0,
        "explanation": "A model keeps no memory between requests. After each tool call the agent adds the result and sends everything so far once more. Gartner says agents need 5 to 30 times more tokens for a task than a standard chatbot. The prompt cache makes the repeated part cheap, but it does not make it disappear.",
    },
]

_base = "curriculum/stage6_ai_factories/02_inside_the_ai_factory"

MATERIALS = {
    0: [("lecture", "Full Lecture", f"{_base}/0_why_answers_need_racks/lecture.md")],
    1: [("lecture", "Full Lecture", f"{_base}/1_factory_in_ten_floors/lecture.md")],
    2: [("lecture", "Full Lecture", f"{_base}/2_bill_and_power/lecture.md")],
    3: [("lecture", "Full Lecture", f"{_base}/3_rack_and_its_wires/lecture.md")],
    4: [("lecture", "Full Lecture", f"{_base}/4_one_question_ten_steps/lecture.md")],
    5: [("lecture", "Full Lecture", f"{_base}/5_prefill_decode_two_caches/lecture.md")],
    6: [("lecture", "Full Lecture", f"{_base}/6_what_a_token_costs/lecture.md")],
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
    return render_template("s6_02/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s6_02/step_{n:02d}.html", **base_ctx(n))
