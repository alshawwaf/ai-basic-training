"""
Lesson 6.1: Workforce AI Security
Flask Blueprint: shadow AI, kinds of data, policy actions, dashboard and risk score.
All computation is client-side (JavaScript), no ML dependencies.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s5_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s5_01"
LESSON_TITLE = "Workforce AI Security"

# ── Simulated AI traffic data ────────────────────────────────────────────
# All figures are invented. One person can hold accounts in several tools:
# 353 people (DEPARTMENTS) hold 752 accounts (AI_APPS).

AI_APPS = [
    {"name": "ChatGPT", "vendor": "OpenAI", "domain": "chatgpt.com", "source": "Browser extension", "cat": "Chatbot",
     "managed": True, "risk": "Medium", "users": 312, "sessions": 8420, "note": "The widest use, and the company has a licence."},
    {"name": "Claude", "vendor": "Anthropic", "domain": "claude.ai", "source": "Browser extension", "cat": "Chatbot",
     "managed": True, "risk": "Low", "users": 187, "sessions": 4210, "note": "Rules for the company account can stay light."},
    {"name": "Copilot", "vendor": "GitHub", "domain": "githubcopilot.com", "source": "Desktop client", "cat": "Coding assistant",
     "managed": True, "risk": "Medium", "users": 94, "sessions": 6830, "note": "It reads source code all day, so check what it may send."},
    {"name": "Gemini", "vendor": "Google", "domain": "gemini.google.com", "source": "Browser extension", "cat": "Chatbot",
     "managed": False, "risk": "Medium", "users": 63, "sessions": 1540, "note": "Move these people to an approved chatbot."},
    {"name": "Perplexity", "vendor": "Perplexity", "domain": "perplexity.ai", "source": "Browser extension", "cat": "AI search",
     "managed": False, "risk": "Low", "users": 41, "sessions": 870, "note": "Search is a real need. Is there an approved tool for it?"},
    {"name": "Cursor", "vendor": "Anysphere", "domain": "cursor.com", "source": "Desktop client", "cat": "Coding assistant",
     "managed": False, "risk": "High", "users": 28, "sessions": 2100, "note": "Few people, heavy use and source code: visit this team first."},
    {"name": "Poe", "vendor": "Quora", "domain": "poe.com", "source": "Browser extension", "cat": "Many models in one chat",
     "managed": False, "risk": "High", "users": 15, "sessions": 340, "note": "Prompts can go to several model providers."},
    {"name": "HuggingChat", "vendor": "Hugging Face", "domain": "huggingface.co", "source": "Browser extension", "cat": "Open models",
     "managed": False, "risk": "Medium", "users": 12, "sessions": 210, "note": "Often a trial by developers. Ask what they test."},
]

DEPARTMENTS = [
    {"name": "Engineering", "users": 120, "staff": 300},
    {"name": "Marketing",   "users": 78,  "staff": 100},
    {"name": "Legal",       "users": 64,  "staff": 80},
    {"name": "Sales",       "users": 45,  "staff": 250},
    {"name": "HR",          "users": 28,  "staff": 60},
    {"name": "Executives",  "users": 18,  "staff": 20},
]

# Sample prompts for the classification exercise. Invented secrets stand in a sentence, never as name = value.
SAMPLE_PROMPTS = [
    {"text": "Summarise the quarterly figures for our board. We publish them next week.",
     "types": ["financial"],
     "why": "The figures are not public yet. No pattern shows that, only the second sentence does."},
    {"text": "Help me write a Python function to parse JSON logs.",
     "types": ["safe"],
     "why": "A general question. The word Python does not make it company code."},
    {"text": "Here is the patient record for John Smith, DOB 03/15/1982, SSN 000-12-3456. Summarise the diagnosis.",
     "types": ["pii", "medical"],
     "why": "The ID number and the birth date have a fixed form. The diagnosis with a name makes it health data too."},
    {"text": "Review this function from our authentication module. It signs each session with the key sk-EXAMPLE-NOT-A-KEY.",
     "types": ["credentials", "source_code"],
     "why": "Two kinds at once. Deal with the key first: whoever holds it can use it."},
    {"text": "What are the best practices for a zero-trust architecture?",
     "types": ["safe"],
     "why": "A security topic, but no word about your own network."},
    {"text": "Translate this marketing email to Spanish: Dear valued customer, our spring offer starts today.",
     "types": ["safe"],
     "why": "The word customer is no personal data. The text is made for the public."},
    {"text": "Our AWS access key is AKIAEXAMPLEEXAMPLE and the secret is EXAMPLE-SECRET. Please help me configure the S3 bucket.",
     "types": ["credentials"],
     "why": "The key has a known form, so a simple pattern finds it."},
    {"text": "List all employees in the London office with salaries over £80,000 and their performance ratings.",
     "types": ["pii", "financial"],
     "why": "People, their pay and their ratings. No name is needed to make this sensitive."},
    {"text": "Explain this function. It works out the discount we give to our ten largest customers.",
     "types": ["source_code"],
     "why": "Internal code. It also shows how the company sets its prices."},
    {"text": "Draft a press release about our partnership with Acme Corp. We announce it next Tuesday.",
     "types": ["confidential"],
     "why": "Harmless next Wednesday, a secret today. Only the meaning tells you."},
]

# Dashboard metrics (30 invented days). The daily values add up to total_interactions,
# day 1 is a Monday, so days 6 and 7 are the first weekend; the kinds of data and the three outcomes each add up to sensitive_events.
DASHBOARD = {
    "total_interactions": 47200,
    "unique_users": 812,
    "total_employees": 2000,
    "adoption_pct": 41,
    "sensitive_events": 1340,
    "pii_redacted": 487,
    "code_blocked": 218,
    "warnings_continued": 635,
    "shadow_apps": 7,
    "after_hours_pct": 31,
    "managed_pct": 62,
    "unmanaged_pct": 38,
    "daily_trend": [1410, 1490, 1540, 1580, 1530, 760, 700, 1620, 1690, 1740,
                    1780, 1710, 830, 780, 1810, 1880, 1930, 1970, 1890, 930,
                    870, 1960, 2030, 2080, 2120, 2040, 1030, 970, 2230, 2300],
    "by_app": [
        {"name": "ChatGPT", "pct": 61},
        {"name": "Copilot", "pct": 24},
        {"name": "Gemini",  "pct": 9},
        {"name": "Claude",  "pct": 4},
        {"name": "Other",   "pct": 2},
    ],
    "sensitive_by_type": [
        {"type": "Personal data", "count": 487},
        {"type": "Source code", "count": 312},
        {"type": "Financial data", "count": 234},
        {"type": "Business secrets", "count": 151},
        {"type": "Credentials", "count": 89},
        {"type": "Health data", "count": 67},
    ],
}

# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "The Shadow AI Problem",  "sub": "Find the tools, the accounts and the people behind them", "icon": "shadow-ai"},
    {"id": 1, "title": "Data at Risk",            "sub": "Recognise sensitive data in ten prompts",                 "icon": "data-shield"},
    {"id": 2, "title": "The Six Policy Actions",  "sub": "Allow, Detect, Ask, Redact, Prevent, Block",              "icon": "policy-list"},
    {"id": 3, "title": "Policy Matrix Builder",   "sub": "One action for each tool and each kind of data",          "icon": "policy-matrix"},
    {"id": 4, "title": "Redaction in Action",     "sub": "Hide the value, keep the question",                       "icon": "redact-bars"},
    {"id": 5, "title": "Dashboard Deep Dive",     "sub": "Five questions that turn numbers into a decision",        "icon": "dashboard-charts"},
    {"id": 6, "title": "Risk Scoring",            "sub": "Build a score for one user, and find its blind spot",     "icon": "risk-meter"},
    {"id": 7, "title": "The Full Picture",        "sub": "Follow one prompt, and answer the customer",              "icon": "puzzle-full"},
]

CHALLENGES = {
    0: {
        "q": "Your customer says: 'We already block AI at the firewall.' Name three things this block does not show.",
        "a": "1. <strong>Private devices:</strong> a phone on mobile data never passes the firewall. 2. <strong>AI inside other products:</strong> writing assistants, meeting recorders and browser extensions send text to AI services under names that nobody listed. 3. <strong>The past:</strong> nobody knows what was sent before the block, or with which account. A block closes one address. Discovery tells the customer which addresses matter.",
    },
    1: {
        "q": "A prompt contains a customer name and a working AWS key. Which one do you deal with first, and what do you do?",
        "a": "The <strong>key</strong>. Whoever holds it can use it at once, while misuse of a name takes more effort. Stopping the next prompt is not enough: <strong>revoke and replace the key</strong>, then search the cloud logs for its use. In the policy, put the rule for credentials above the rule for personal data. The name still counts, because privacy law may ask for a report.",
    },
    2: {
        "q": "A customer wants to start with Block on everything. Why is Detect a better first step, and what is the one exception?",
        "a": "With <strong>Detect</strong> you learn who uses which tool for what, and nobody is interrupted. Block on the first day hides this: people move to private phones, and you write rules by guesswork. The administration guide calls the first phase <strong>discovery mode</strong>. The exception is <strong>credentials</strong>. No honest task needs a real password in a prompt, so stop them from day one. Agree on an end date, because Detect protects nothing.",
    },
    3: {
        "q": "Your policy redacts customer data on the company account of ChatGPT, but blocks ChatGPT with a private account. A user asks why the same tool has two rules. What do you answer?",
        "a": "It is the same website under <strong>different terms</strong>. OpenAI uses personal chats for training unless the user turns that off. By default it does not use content from Business, Enterprise and Edu workspaces. The company also has a contract, an administrator and a log only for its own workspace. So the <strong>account</strong> decides, not the name of the tool. End with help: tell the user how to get a company account.",
    },
    4: {
        "q": "A redacted prompt has lost so much that the AI gives a useless answer. What can you offer the user?",
        "a": "The hidden value was part of the task, so Redact is the wrong action here. Three ways out: 1. <strong>Ask</strong> instead of Redact: the user confirms, and the reason is logged. 2. <strong>Invented values</strong> with the same structure, such as a made-up salary list. 3. A <strong>model in your own data centre</strong> for work that needs the real data. Choose by the damage: for patient data the first way is usually not enough.",
    },
    5: {
        "q": "In your event data, 31% of the AI use happens outside office hours. Is this a risk? How do you find out?",
        "a": "The number alone cannot say. Ask three things. <strong>Who?</strong> A team in another time zone or developers before a release are normal. <strong>Which data?</strong> Night work with source code or customer lists deserves a look. <strong>Since when?</strong> A sudden rise for one person matters more than a steady 31% for all. The Overview page has no widget for this, so you work it out from the events, for example in a SIEM.",
    },
    6: {
        "q": "Your score for one user jumps from 15 to 78 in a day: 50 uploads, many more prompts, a high share of sensitive data and late hours. Is this person malicious?",
        "a": "You do not know yet. The score measures <strong>how unusual</strong> the day was, not why. Check three things: the <strong>files</strong> (pictures for a campaign, or source code?), the <strong>order</strong> (did a manager ask for a migration?) and the <strong>history</strong> (first time, or a pattern?). Then talk to the person. Remember the opposite case too: 50 uploads on an otherwise quiet day give only 23 points, so keep a fixed rule beside the score.",
    },
    7: {
        "q": "A customer asks: 'Why do I need Workforce AI Security if I already have DLP?' What do you say?",
        "a": "Be honest: the data rules of Workforce AI Security are DLP rules too. The difference is what comes with them. 1. <strong>Discovery</strong> of AI apps and agents. 2. <strong>Managed and unmanaged accounts:</strong> the same tool, a different policy. 3. <strong>Rules for MCP servers and tools</strong>, and detection of prompt injection. 4. <strong>Ask and Redact</strong> for prompts, while the user is still typing. Then ask what the present DLP shows about AI today. The two work next to each other.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A company blocks the address of one chatbot at the firewall. Why is shadow AI still there?",
        "options": [
            "Firewall rules for AI services expire after 24 hours",
            "People reach AI on phones with mobile data, and through AI features inside approved products",
            "Chatbots change their address every day, so no rule can match them",
            "A firewall cannot block web applications",
        ],
        "answer": 1,
        "explanation": "The rule works for one address on one network. It does not reach <strong>private devices</strong>, <strong>AI inside other products</strong> or tools that nobody has listed. Discovery on the managed devices shows these tools and accounts. Private phones stay out of view, and you should say so.",
    },
    {
        "q": "1,000 prompts contain 40 risky ones. A detector catches 36 of them and also flags 48 harmless prompts. What does this mean for the users?",
        "options": [
            "Nothing, because the detector finds 90% of the risky prompts",
            "36 honest users are stopped",
            "The detector is wrong in 48 of 1,000 cases, so 95% of the alarms are real",
            "More than half of the alarms hit somebody who did nothing wrong",
        ],
        "answer": 3,
        "explanation": "There are 36 + 48 = 84 alarms, and 48 of them are false. <strong>Precision is 43%</strong>, although recall is 90%. Risky prompts are rare, so even a small error rate on the harmless ones produces many false alarms. Watch a rule with Detect before you enforce it.",
    },
    {
        "q": "A customer wants to set every rule to Block on the first day. What do you recommend?",
        "options": [
            "Start with Detect, stop credentials at once, read the events, then tighten single rules by an agreed date",
            "Agree, because security comes first",
            "Allow everything until the first incident",
            "Start with Detect and leave it there, because an event is protection enough",
        ],
        "answer": 0,
        "explanation": "The administration guide calls this <strong>discovery mode</strong>. You learn what is normal before you interrupt people. <strong>Credentials</strong> are the exception, and the <strong>end date</strong> matters: Detect records, but it stops nothing.",
    },
    {
        "q": "Which request still gets a good answer after its sensitive values were redacted?",
        "options": [
            "'Which of these two salaries is fairer?'",
            "'Summarise the history of this patient, with all dates and values.'",
            "'Make this complaint from a customer more polite.'",
            "'Is this account number valid?'",
        ],
        "answer": 2,
        "explanation": "Redaction fits when the <strong>task does not depend on the hidden value</strong>. A polite letter needs the complaint, not the name or the number. In the other three requests the value is the question. Use Ask, invented values or a model of your own there.",
    },
    {
        "q": "A dashboard shows 1,340 events with sensitive data. 487 were redacted, 218 uploads were blocked, and in 635 cases the user gave a reason and continued. What do you look at first?",
        "options": [
            "The 487 redacted events, because it is the action that worked",
            "The 635 reasons, because in these cases the data went out",
            "The total number of interactions, because it is the largest number",
            "The 218 blocked uploads, because they are still on their way",
        ],
        "answer": 1,
        "explanation": "635 of 1,340 is <strong>47%</strong>: almost half of the sensitive events ended with the data leaving. The logged reasons tell you what to do. If many people give the same good reason, an approved tool is missing or the rule is wrong.",
    },
    {
        "q": "A teaching score gives at most 20 points to each of five habits. A user uploads 50 files on an otherwise normal day and gets 23 of 100 points. What do you learn?",
        "options": [
            "50 uploads are harmless, because the score is low",
            "The score is broken and should be switched off",
            "The user is malicious, because 23 is above zero",
            "With equal weights one extreme habit stays hidden, so add a fixed rule beside the score",
        ],
        "answer": 3,
        "explanation": "The cap of 20 points keeps a single habit from raising the alarm. A <strong>rule beside the score</strong>, such as 'review every upload of 50 files', closes this gap. The score itself remains useful for sorting people for review. Why the day was unusual, only a person can find out.",
    },
]

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage5_cp_ai_security/01_workforce_ai_security"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_shadow_ai/lecture.md"),
        ("lab", "Exercise", f"{_base}/1_shadow_ai/handson.md")],
    1: [("lecture", "Lecture", f"{_base}/2_data_at_risk/lecture.md"),
        ("lab", "Exercise", f"{_base}/2_data_at_risk/handson.md")],
    2: [("lecture", "Lecture", f"{_base}/3_policy_actions/lecture.md"),
        ("lab", "Exercise", f"{_base}/3_policy_actions/handson.md")],
    3: [("lecture", "Lecture", f"{_base}/4_policy_matrix/lecture.md"),
        ("lab", "Exercise", f"{_base}/4_policy_matrix/handson.md")],
    4: [("lecture", "Lecture", f"{_base}/5_redaction/lecture.md")],
    5: [("lecture", "Lecture", f"{_base}/6_dashboard/lecture.md"),
        ("lab", "Exercise", f"{_base}/6_dashboard/handson.md")],
    6: [("lecture", "Lecture", f"{_base}/7_risk_scoring/lecture.md")],
    7: [("lecture", "Lecture", f"{_base}/8_full_picture/lecture.md"),
        ("lab", "Exercise", f"{_base}/8_full_picture/handson.md")],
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
    return render_template("s5_01/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404

    ctx = base_ctx(n)

    if n == 0:
        ctx["ai_apps"] = AI_APPS
        ctx["departments"] = DEPARTMENTS

    elif n == 1:
        ctx["prompts"] = SAMPLE_PROMPTS

    elif n == 5:
        ctx["dashboard"] = DASHBOARD

    return render_template(f"s5_01/step_{n:02d}.html", **ctx)
