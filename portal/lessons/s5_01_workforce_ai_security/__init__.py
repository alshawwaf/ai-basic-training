"""
Lesson 5.1 — Workforce AI Security
Flask Blueprint — interactive exploration of shadow AI, data classification,
policy enforcement, and dashboard interpretation.
All computation is client-side (JavaScript) — no ML dependencies.
"""

import random
from flask import Blueprint, render_template

bp = Blueprint(
    "s5_01",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s5_01"
LESSON_TITLE = "Workforce AI Security"

# ── Simulated AI traffic data ────────────────────────────────────────────

AI_APPS = [
    {"name": "ChatGPT",   "vendor": "OpenAI",     "cat": "General LLM",     "managed": True,  "risk": "Medium", "users": 312, "sessions": 8420},
    {"name": "Claude",    "vendor": "Anthropic",   "cat": "General LLM",     "managed": True,  "risk": "Low",    "users": 187, "sessions": 4210},
    {"name": "Copilot",   "vendor": "GitHub",      "cat": "Code Assistant",  "managed": True,  "risk": "Medium", "users": 94,  "sessions": 6830},
    {"name": "Gemini",    "vendor": "Google",      "cat": "General LLM",     "managed": False, "risk": "Medium", "users": 63,  "sessions": 1540},
    {"name": "Perplexity","vendor": "Perplexity",  "cat": "Search LLM",      "managed": False, "risk": "Low",    "users": 41,  "sessions": 870},
    {"name": "Cursor",    "vendor": "Cursor Inc.", "cat": "Code Assistant",  "managed": False, "risk": "High",   "users": 28,  "sessions": 2100},
    {"name": "Poe",       "vendor": "Quora",       "cat": "Multi-model",     "managed": False, "risk": "High",   "users": 15,  "sessions": 340},
    {"name": "Hugging Face Chat", "vendor": "HF",  "cat": "Open Source LLM", "managed": False, "risk": "Medium", "users": 12,  "sessions": 210},
]

DEPARTMENTS = [
    {"name": "Engineering", "users": 120, "pct": 34},
    {"name": "Marketing",   "users": 78,  "pct": 22},
    {"name": "Legal",       "users": 64,  "pct": 18},
    {"name": "Sales",       "users": 45,  "pct": 13},
    {"name": "HR",          "users": 28,  "pct": 8},
    {"name": "Executive",   "users": 18,  "pct": 5},
]

# Sample prompts for classification exercise
SAMPLE_PROMPTS = [
    {"text": "Summarise the latest quarterly earnings report for our board presentation",
     "types": ["financial"], "risk": "high"},
    {"text": "Help me write a Python function to parse JSON logs",
     "types": ["safe"], "risk": "low"},
    {"text": "Here is the patient record for John Smith, DOB 03/15/1982, SSN 000-12-3456. Summarise the diagnosis.",
     "types": ["pii", "medical"], "risk": "critical"},
    {"text": "Review this code from our authentication module: def verify_token(token, secret_key='sk-EXAMPLE-NOT-A-KEY'):",
     "types": ["credentials", "source_code"], "risk": "critical"},
    {"text": "What are the best practices for implementing zero-trust architecture?",
     "types": ["safe"], "risk": "low"},
    {"text": "Translate this marketing email to Spanish: Dear valued customer...",
     "types": ["safe"], "risk": "low"},
    {"text": "Our AWS access key is AKIAEXAMPLEEXAMPLE and the secret is EXAMPLE-SECRET. Please help me configure the S3 bucket.",
     "types": ["credentials"], "risk": "critical"},
    {"text": "List all employees in the London office with salaries over £80,000 and their performance ratings",
     "types": ["pii", "financial"], "risk": "high"},
    {"text": "Analyse this network capture: src_ip=10.0.5.23 dst_ip=203.0.113.1 port=4444 payload=0x4d5a90...",
     "types": ["source_code"], "risk": "medium"},
    {"text": "Draft a press release about our new partnership with Acme Corp, announced next Tuesday",
     "types": ["confidential"], "risk": "medium"},
]

# Dashboard metrics (30-day simulated data)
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
    "daily_trend": [1200, 1350, 1480, 1520, 1610, 1540, 980, 1020, 1680, 1720,
                    1810, 1790, 1850, 1900, 920, 870, 1950, 2010, 2100, 2050,
                    2150, 2200, 1050, 980, 2250, 2300, 2180, 2350, 2400, 2450],
    "by_app": [
        {"name": "ChatGPT", "pct": 61, "sessions": 28792},
        {"name": "Copilot", "pct": 24, "sessions": 11328},
        {"name": "Gemini",  "pct": 9,  "sessions": 4248},
        {"name": "Claude",  "pct": 4,  "sessions": 1888},
        {"name": "Other",   "pct": 2,  "sessions": 944},
    ],
    "sensitive_by_type": [
        {"type": "PII", "count": 487, "color": "#e11d48"},
        {"type": "Source Code", "count": 312, "color": "#7c3aed"},
        {"type": "Credentials", "count": 89, "color": "#f59e0b"},
        {"type": "Financial", "count": 234, "color": "#0891b2"},
        {"type": "Medical/PHI", "count": 67, "color": "#059669"},
        {"type": "Confidential", "count": 151, "color": "#6366f1"},
    ],
}

# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "The Shadow AI Problem",  "sub": "What you can't see can hurt you",                  "icon": "shadow-ai"},
    {"id": 1, "title": "Data at Risk",            "sub": "Classify sensitive content",                       "icon": "data-shield"},
    {"id": 2, "title": "The Six Policy Actions",  "sub": "Allow, Prevent, Redact, Detect, Block, Ask",       "icon": "policy-list"},
    {"id": 3, "title": "Policy Matrix Builder",   "sub": "Design your own policy",                           "icon": "policy-matrix"},
    {"id": 4, "title": "Redaction in Action",     "sub": "Strip sensitive data in real time",                "icon": "redact-bars"},
    {"id": 5, "title": "Dashboard Deep Dive",     "sub": "Read the metrics like a SOC analyst",              "icon": "dashboard-charts"},
    {"id": 6, "title": "Risk Scoring",            "sub": "Build a user score from AI usage events",            "icon": "risk-meter"},
    {"id": 7, "title": "The Full Picture",        "sub": "Connecting all stages to Workforce AI Security",   "icon": "puzzle-full"},
]

CHALLENGES = {
    0: {
        "q": "Your customer says 'We already block AI at the firewall.' What do they miss? List 3 blind spots.",
        "a": "1. <strong>Personal devices</strong> — employees use ChatGPT on their phones over mobile data. 2. <strong>Embedded AI</strong> — tools like Notion AI, Grammarly, and browser extensions send data to AI APIs without being 'AI apps'. 3. <strong>No visibility</strong> — they don't know what was being sent before the block, so they can't assess past exposure. Blocking ≠ security. <strong>Governance = visibility + control.</strong>",
    },
    1: {
        "q": "A prompt contains a customer name AND an AWS key. Which classification matters more? Why?",
        "a": "The <strong>credential</strong> is more critical — a leaked AWS key provides direct access to infrastructure and can be exploited within minutes by automated scanners. PII exposure is serious but typically requires social engineering to weaponise. When several Workforce AI Security policies find something in the same interaction, <strong>the strictest action applies</strong>.",
    },
    2: {
        "q": "A customer wants to start with 'Block' on everything. Why is 'Detect' a better first step?",
        "a": "<strong>Detect mode</strong> lets you see the real usage patterns before disrupting workflows. If you block immediately, you'll face employee backlash, shadow workarounds, and you won't know what you're actually protecting against. The administration guide calls this <strong>discovery mode</strong>: Detect → read the events → move rules to Ask, Block or Prevent.",
    },
    3: {
        "q": "Your policy blocks PII in ChatGPT but allows it in Claude. A user asks why. What's your answer?",
        "a": "Different AI services, and different plans of the same service, have different <strong>data terms</strong>. OpenAI, for example, uses personal ChatGPT chats for training by default, but not content from Business, Enterprise and Edu workspaces. If the company has a contract with one vendor and staff use personal accounts with the other, the risk is not the same. This is why <strong>per-app, per-data-type policies</strong> are necessary.",
    },
    4: {
        "q": "A redacted prompt loses critical context and the AI gives a useless response. How do you handle this?",
        "a": "This is the <strong>utility vs security trade-off</strong>. Options: 1. Use <strong>Ask</strong> action instead — let the user justify the sensitive data. 2. Let the user <strong>replace the values with synthetic data</strong> (fake names, placeholder IPs) that preserves structure. 3. Use an <strong>on-prem AI</strong> for prompts requiring sensitive context. The best solution depends on the use case.",
    },
    5: {
        "q": "Your event data shows 31% after-hours AI usage. Is this a risk indicator or normal? How would you investigate?",
        "a": "It depends on context. Check: 1. <strong>Which departments?</strong> Engineering working late is normal; HR at 2am is suspicious. 2. <strong>What data types?</strong> After-hours + sensitive data = higher risk. 3. <strong>Trend</strong> — is it growing? A sudden spike may indicate a departing employee exfiltrating data. <strong>Context turns a metric into an insight.</strong> This number is not a widget on the product's Overview page: you work it out from the events, for example in a SIEM.",
    },
    6: {
        "q": "You score users in your SIEM from exported AI events. One score jumps from 15 to 78 in one day. They uploaded 50 files to ChatGPT. Is this malicious?",
        "a": "Not necessarily. Check: 1. <strong>File types</strong> — marketing images vs source code. 2. <strong>Context</strong> — were they told to migrate docs? 3. <strong>History</strong> — is this their first spike or a pattern? Anomaly detection flags the <strong>deviation</strong>; human judgement determines the <strong>intent</strong>. This is the anomaly detection approach from Stage 2. Workforce AI Security itself gives no such user score.",
    },
    7: {
        "q": "A customer asks: 'Why do I need Workforce AI Security if I already have DLP?' What do you say?",
        "a": "Be honest: the data rules of Workforce AI Security are DLP rules too. The difference is what comes with them: 1. <strong>Discovery</strong> of AI apps and agents 2. <strong>Managed and unmanaged accounts</strong> — the same tool, a different policy 3. <strong>Rules for MCP servers and tools</strong>, and detection of prompt injection 4. Checks on <strong>prompts and pasted text</strong> while the user types, with Ask and Redact as options. They are complementary layers.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "Your company blocks <code>chat.openai.com</code> at the firewall. Why does this <strong>not</strong> solve the shadow AI problem?",
        "options": [
            "ChatGPT doesn't use that domain",
            "Employees still reach AI through personal devices on mobile data, which bypass the firewall, and through embedded AI in approved tools (Notion AI, Grammarly) and browser extensions, which use other domains that a single block rule does not match",
            "Firewall rules expire after 24 hours",
            "OpenAI rotates its IP addresses too fast to block",
        ],
        "answer": 1,
        "explanation": "Blocking a single domain gives a false sense of security. Shadow AI enters through <strong>personal devices, mobile networks, embedded AI features</strong> in otherwise-approved tools, and API calls from developer environments. Workforce AI Security shows the AI apps in the browser, on the desktop and in developer tools of the devices you manage &mdash; blocking one URL does not.",
    },
    {
        "q": "A prompt contains both a customer name and an AWS secret key. Which classification takes priority and why?",
        "options": [
            "PII &mdash; names are always the highest risk",
            "They're equal &mdash; flag both at the same severity",
            "Credentials &mdash; a leaked key gives direct infrastructure access exploitable in minutes; PII requires social engineering to weaponise",
            "Neither &mdash; the prompt should be blocked entirely regardless of classification",
        ],
        "answer": 2,
        "explanation": "A leaked AWS key can be exploited by automated scanners within minutes of exposure. PII is serious but typically requires additional steps to weaponise. Credential leaks are <strong>immediate, direct-access risks</strong>. When several Workforce AI Security policies find something in the same interaction, the strictest action applies.",
    },
    {
        "q": "A customer wants to start enforcement by setting every policy to <strong>Block</strong>. What do you recommend instead?",
        "options": [
            "Block everything &mdash; security first",
            "Start in <strong>Detect</strong> mode to understand real usage patterns, then design targeted policies based on data, then enforce gradually",
            "Allow everything &mdash; don't disrupt workflows",
            "Only block after a data breach occurs",
        ],
        "answer": 1,
        "explanation": "Blocking without visibility causes employee backlash, shadow workarounds (personal devices), and you never learn what you're protecting against. The path is <strong>Detect &rarr; Analyse &rarr; Design targeted policies &rarr; Enforce gradually</strong>. The administration guide describes it as discovery mode. Data-driven policy beats guesswork.",
    },
    {
        "q": "Your event data shows that 31% of AI usage happens after business hours. What <strong>additional context</strong> do you need before treating this as a risk?",
        "options": [
            "No additional context needed &mdash; after-hours usage is always suspicious",
            "Which departments, what data types are involved, and whether the trend is growing &mdash; Engineering working late is normal; HR at 2 AM with sensitive data is not",
            "Only the total number of sessions",
            "The user's job title is sufficient",
        ],
        "answer": 1,
        "explanation": "A metric without context is just a number. <strong>Department + data type + trend</strong> turns it into an insight. Engineering at midnight is likely normal; HR accessing salary data at 2 AM during notice period is a potential exfiltration indicator. Context is everything.",
    },
    {
        "q": "You score AI usage per user in your SIEM. One score spikes from 15 to 78 after the user uploads 50 files to ChatGPT. Is this malicious?",
        "options": [
            "Yes &mdash; any score above 50 is malicious",
            "No &mdash; high volume is always fine for power users",
            "Not necessarily &mdash; check file types, business context, and history; anomaly detection flags the <em>deviation</em>, human judgement determines <em>intent</em>",
            "Ignore it &mdash; risk scores are unreliable",
        ],
        "answer": 2,
        "explanation": "A score like this works like UEBA: it detects <strong>statistical anomalies</strong>, not malice. Uploading 50 marketing images for a campaign is benign; uploading 50 source files the week before resignation is not. The system flags the deviation &mdash; <strong>investigation determines intent</strong>.",
    },
]

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage5_cp_ai_security/01_workforce_ai_security"

MATERIALS = {
    0: [("lecture", "Workforce AI Security", f"{_base}/README.md"),
        ("lab", "Discussion Guide", f"{_base}/discussion_guide.md")],
    1: [("lecture", "Workforce AI Security", f"{_base}/README.md"),
        ("lab", "Discussion Guide", f"{_base}/discussion_guide.md")],
    2: [("lecture", "Workforce AI Security", f"{_base}/README.md")],
    3: [("lecture", "Workforce AI Security", f"{_base}/README.md"),
        ("lab", "Discussion Guide", f"{_base}/discussion_guide.md")],
    4: [("lecture", "Workforce AI Security", f"{_base}/README.md")],
    5: [("lecture", "Workforce AI Security", f"{_base}/README.md"),
        ("lab", "Discussion Guide", f"{_base}/discussion_guide.md")],
    6: [("lecture", "Workforce AI Security", f"{_base}/README.md")],
    7: [("lecture", "Workforce AI Security", f"{_base}/README.md")],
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

    elif n == 6:
        ctx["departments"] = DEPARTMENTS

    return render_template(f"s5_01/step_{n:02d}.html", **ctx)
