"""
Lesson 6.7: Positioning Check Point AI Security
Flask Blueprint for the workshop that ends the course.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s5_04",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s5_04"
LESSON_TITLE = "Positioning Check Point AI Security"

STEPS = [
    {"id": 0, "title": "Four Customer Concerns",
     "sub": "Hear where the worry comes from, then name the product",
     "icon": "three-layers"},
    {"id": 1, "title": "Competitive Positioning",
     "sub": "Accept what others do well, then ask the right question",
     "icon": "compete-bars"},
    {"id": 2, "title": "Building Your Demo",
     "sub": "Three demos of five minutes, and a whiteboard for the AI factory",
     "icon": "demo-screen"},
    {"id": 3, "title": "Role-Play Scenarios",
     "sub": "The CISO, the builder, the SOC and the AI factory operator",
     "icon": "roleplay-masks"},
]

CHALLENGES = {
    0: {
        "q": "A customer says: 'We don't use AI yet, so we don't need AI security.' How do you respond?",
        "a": "Do not contradict, offer a look. The average organisation ran <strong>ten AI applications in a month</strong> (Check Point AI Security Report 2026), and many arrive without approval. So: 'That would be unusual, and good to know for certain. Shall we check?' Workforce AI Security in <strong>Detect mode</strong> records and blocks nothing. After some weeks the customer has a list instead of an opinion.",
    },
    1: {
        "q": "The customer runs everything on Microsoft and already has Purview. What do you accept, and what do you ask?",
        "a": "Accept that Purview also covers AI sites such as ChatGPT, Claude and Gemini. Then ask three things. Is the <strong>pay-as-you-go billing</strong> on that Microsoft asks for these sites? Which <strong>devices and browsers</strong> are covered? Who protects the <strong>AI apps they build</strong>, on any model? Position Check Point next to Purview for the parts where the answer is 'nobody'.",
    },
    2: {
        "q": "Your playground demo starts, you send the attack with the scan on, and nothing is flagged. What is the likely cause, and what do you do in the room?",
        "a": "First suspect the setting: a project in <strong>Detect mode</strong> reports <code>flagged: false</code> for everything. Say so openly: 'This project only watches. That is also how you would start.' Then switch to <strong>Enforce</strong> and send the same text again. If it still passes, say that no detector catches everything, and show the policy level. A run through all five minutes one hour earlier would have found it.",
    },
    3: {
        "q": "An operator of GPU servers asks: 'If I buy your firewall for the network card, are my models safe?' Give an honest answer in three sentences.",
        "a": "'<strong>It protects the servers around the model:</strong> it stops one server from opening SSH to the next, and data from leaving to unknown addresses. It does <strong>not see GPU-to-GPU traffic</strong>, and it does not judge the text of a prompt. For the text you need <strong>AI Guardrails</strong>, which can run in your own data centre.' Then ask which card carries the storage traffic. A limit you name yourself makes the rest believable.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A customer says: 'We run our own model on our own GPU servers. Can a user trick it with a prompt?' Which product do you lead with?",
        "options": [
            "The AI Factory Firewall, because the servers belong to the customer",
            "Workforce AI Security, because users are involved",
            "AI Guardrails, because the worry is the text of the prompt",
            "AI Agent Security, because the model acts for the user",
        ],
        "answer": 2,
        "explanation": "Listen for the worry, not for the hardware. The firewall on the network card decides about <strong>connections</strong>: it allows the port of the service and does not judge the text. AI Guardrails checks the <strong>text</strong>, and it can run in the customer's own data centre.",
    },
    {
        "q": "'We already have DLP. Why do we need AI-specific security?' Which answer is right?",
        "options": [
            "DLP looks for sensitive data. An injected order such as 'ignore your instructions' contains none, so DLP has nothing to match",
            "DLP does not work on AI traffic at all, so it has to be replaced",
            "DLP is slower than AI Guardrails",
            "You do not need it, DLP covers prompt injection as well",
        ],
        "answer": 0,
        "explanation": "DLP finds <strong>data</strong>, also in a prompt, so keep it. Prompt injection is an <strong>order in plain language</strong> without a card number or a name. The two are layers next to each other: one protects the data, the other the application.",
    },
    {
        "q": "Which sentence can you say in a meeting without having to take it back later?",
        "options": [
            "'Purview only sees Microsoft's own AI tools.'",
            "'You manage all our AI products in one console.'",
            "'Nobody else covers employees, applications and agents.'",
            "'AI Agent Security is an early access release, so let us check your platforms first.'",
        ],
        "answer": 3,
        "explanation": "The other three are wrong and easy to check. Purview also covers sites such as ChatGPT and Gemini. Our products use the portal, a dashboard and SmartConsole. Four large vendors cover the same three areas. <strong>A limit you name yourself</strong> earns trust.",
    },
    {
        "q": "A customer wants a proof of concept and has no preference. Where do you start?",
        "options": [
            "With all three products at once, to show the breadth",
            "With Workforce AI Security in Detect mode: nobody is disturbed, and the first result is the customer's own data",
            "With AI Agent Security, because agents are the newest topic",
            "With Workforce AI Security in Block mode, so that the effect is visible at once",
        ],
        "answer": 1,
        "explanation": "Detect records and changes nothing, so it needs few decisions. After some weeks the customer sees which tools are in use and what goes in. <strong>Visibility first, rules second.</strong> Starting with a block hides the usage you wanted to see.",
    },
    {
        "q": "The CISO asks: 'Can you guarantee that no data will leak to AI tools?' What do you say?",
        "options": [
            "'Yes, if you buy all three products.'",
            "'Yes, in Block mode.'",
            "'No. We reduce the risk with rules, redaction and a record of what happens, and you will see what still gets through.'",
            "'I am not allowed to answer that.'",
        ],
        "answer": 2,
        "explanation": "No product can guarantee it, and the CISO knows. Name what is <strong>reduced, by which rule, and how it is measured</strong>. A total block does not help either: some people move to private phones and laptops that nobody sees.",
    },
    {
        "q": "An operator hosts GPU servers for several tenants. What does the AI Factory Firewall on the network card see?",
        "options": [
            "Traffic from one server to the next that crosses the card",
            "Traffic between the GPUs inside the rack",
            "Whether a prompt is an attack",
            "Only traffic that enters through the edge of the network",
        ],
        "answer": 0,
        "explanation": "It is a Check Point gateway on the card, in the path of <strong>server-to-server, storage and outgoing traffic</strong>. GPU-to-GPU traffic has its own network and never crosses the card. The edge belongs to the perimeter firewall, and the prompt to AI Guardrails.",
    },
]

_base = "curriculum/stage5_cp_ai_security/04_positioning_cp_ai"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_four_customer_concerns/lecture.md"),
        ("lab", "Exercise", f"{_base}/1_four_customer_concerns/handson.md")],
    1: [("lecture", "Lecture", f"{_base}/2_competitive_positioning/lecture.md"),
        ("lab", "Exercise", f"{_base}/2_competitive_positioning/handson.md")],
    2: [("lecture", "Lecture", f"{_base}/3_building_your_demo/lecture.md"),
        ("lab", "Exercise", f"{_base}/3_building_your_demo/handson.md")],
    3: [("lecture", "Lecture", f"{_base}/4_role_play/lecture.md"),
        ("lab", "Exercise", f"{_base}/4_role_play/handson.md")],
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
    return render_template("s5_04/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s5_04/step_{n:02d}.html", **base_ctx(n))
