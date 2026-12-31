"""
Lesson 6.6: AI Governance and Law
Flask Blueprint: laws, standards and frameworks for AI, the EU AI Act, evidence, the AI inventory.
All computation is client-side (JavaScript), no ML dependencies.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s5_07",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s5_07"
LESSON_TITLE = "AI Governance and Law"

# ── Step metadata ─────────────────────────────────────────────────────────

STEPS = [
    {"id": 0, "title": "Who Asks for What",         "sub": "Tell a law from a standard, a framework and a catalogue", "icon": "rule-shelf"},
    {"id": 1, "title": "The EU AI Act",             "sub": "Sort eight uses by risk, then move the date",            "icon": "risk-steps"},
    {"id": 2, "title": "From Framework to Control", "sub": "Eight requirements, and who can prove each one",         "icon": "proof-chain"},
    {"id": 3, "title": "The AI Inventory",          "sub": "Find the AI in one page, then find who owns it",         "icon": "ai-inventory"},
]

CHALLENGES = {
    0: {
        "q": "A customer says: 'Our ISO/IEC 42001 certificate arrives in March, so the EU AI Act is done.' What do you answer?",
        "a": "Congratulate them first, then separate the two. The certificate shows that the company <strong>runs a management system</strong> for AI: a policy, roles, risk assessments, audits. The AI Act asks about <strong>each single system</strong>: is it banned, high risk, or does it have a transparency duty? Much of the paperwork can be used for both. But only <strong>harmonised standards</strong> listed in the Official Journal create a presumption of conformity under Article 40, and that question belongs to their lawyer. A good next step: ask for the list of AI systems that the certificate covers.",
    },
    1: {
        "q": "A bank in Vienna buys a finished tool that sorts job applications. Which class is it, which role does the bank have, and from when do the high-risk duties apply?",
        "a": "Sorting applications stands in <strong>Annex III</strong>, point 4, so the tool is normally high risk. The bank uses a finished product under its own authority, so it is the <strong>deployer</strong>. The vendor is the provider. The high-risk duties apply from <strong>2 December 2027</strong>. The bank then has to follow the instructions, name a competent person for oversight, keep the logs for at least six months and inform staff and applicants. If it sells the tool under its own name, it becomes a provider with the longer list of duties. The bank's lawyer confirms the class.",
    },
    2: {
        "q": "A CISO asks: 'If I buy all of this, am I compliant?' Give an answer of three sentences.",
        "a": "For example: 'No product makes you compliant, ours included. What you get is <strong>evidence</strong> for some of the requirements: a list of the AI in use, a log of the checks, a report from an attack test. The <strong>purpose</strong> of each system, the risk to people, the person who oversees it and the quality of the data stay your decisions, and I can show you which rows those are.' The answer costs nothing and wins trust, because the CISO has heard the opposite from somebody else.",
    },
    3: {
        "q": "Discovery has produced a list of 40 AI tools and agents. The customer says: 'Now we have our AI inventory.' What is missing?",
        "a": "A list says <strong>what exists</strong>. An inventory also says <strong>who answers for it</strong>. Four things are missing: 1. an <strong>owner</strong> with a name for each entry. 2. the <strong>purpose</strong> and the people it affects, which decide the class under the EU AI Act. 3. the <strong>data</strong> it touches. 4. what discovery cannot see: AI inside bought software, models in the company's own programs and their training data. Suggest a first goal: every entry has an owner by an agreed date.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "Which of these documents can a company be certified against by an independent auditor?",
        "options": [
            "The NIST AI Risk Management Framework",
            "MITRE ATLAS",
            "ISO/IEC 42001",
            "The OWASP Top 10 for LLM Applications",
        ],
        "answer": 2,
        "explanation": "<strong>ISO/IEC 42001</strong> sets requirements for an AI management system, and a certification body can audit them. The NIST framework is voluntary guidance. ATLAS and the OWASP lists describe attacks and risks. Nobody certifies a company against a catalogue.",
    },
    {
        "q": "A customer wants software that reads the emotions of its call-centre staff from their voices, to rate their performance. How does the EU AI Act treat it?",
        "options": [
            "It is prohibited, and has been since 2 February 2025",
            "It is high risk, so the duties start on 2 December 2027",
            "It needs a notice to the staff and nothing else",
            "It is free, because the audio never leaves the company",
        ],
        "answer": 0,
        "explanation": "Article 5 bans AI that infers emotions <strong>at the workplace</strong> and in education, except for medical or safety reasons. The ban has applied since February 2025, and the fine can reach EUR 35 million or 7% of worldwide turnover. Where the audio is stored makes no difference.",
    },
    {
        "q": "What did the 'Digital Omnibus on AI' of July 2026 do to the high-risk rules for uses such as recruitment?",
        "options": [
            "It abolished them",
            "It made them apply at once",
            "It is still a proposal, so nothing has changed",
            "It moved their start from 2 August 2026 to 2 December 2027",
        ],
        "answer": 3,
        "explanation": "Regulation (EU) 2026/1744 stands in the <strong>Official Journal of 24 July 2026</strong> and entered into force on 27 July. For the uses in Annex III the date is now <strong>2 December 2027</strong>, for AI in regulated products 2 August 2028. The duties stayed, the customer got more time.",
    },
    {
        "q": "A customer switches on Workforce AI Security, AI Guardrails, AI Agent Security and AI Red Teaming. Which requirement is still completely open?",
        "options": [
            "A list of the AI tools that employees use",
            "A named person who oversees a high-risk system and may stop it",
            "A record of the attacks that were stopped at run time",
            "A test report that shows how the application reacts to attacks",
        ],
        "answer": 1,
        "explanation": "<strong>Human oversight</strong> needs a person with competence, training and authority. No product can supply that person. For the other three a product brings a large part of the evidence, and the customer still adds an owner, a retention period or a decision.",
    },
    {
        "q": "A company lists its AI systems. Which entry causes the most trouble in an audit?",
        "options": [
            "A chatbot whose owner is the marketing team",
            "A coding assistant with a company licence",
            "A pricing model whose author has left, with no owner and no version",
            "A SOC agent that is rated High, with an owner and a review date",
        ],
        "answer": 2,
        "explanation": "Nobody can say <strong>what the model was trained on</strong>, whether it is still right, or who may switch it off. A rating of High with an owner is a managed risk. An entry <strong>without an owner</strong> is a risk that nobody manages.",
    },
    {
        "q": "What is an AI bill of materials?",
        "options": [
            "A machine-readable list of the parts of an AI system: models, data sets, software and where they come from",
            "The invoice for tokens and GPU hours",
            "A list of the employees who may use AI",
            "The certificate that a model is free of bias",
        ],
        "answer": 0,
        "explanation": "It extends the software bill of materials with <strong>models and data sets</strong>. CycloneDX and SPDX both have a format for it, and the G7 cyber agencies published minimum elements in May 2026. It tells you what is inside. It does not tell you that the parts are good.",
    },
]

# ── Course materials mapping ────────────────────────────────────────────────

_base = "curriculum/stage5_cp_ai_security/07_ai_governance"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_who_asks_for_what/lecture.md"),
        ("lab", "Exercise", f"{_base}/1_who_asks_for_what/handson.md")],
    1: [("lecture", "Lecture", f"{_base}/2_the_eu_ai_act/lecture.md"),
        ("lab", "Exercise", f"{_base}/2_the_eu_ai_act/handson.md")],
    2: [("lecture", "Lecture", f"{_base}/3_from_framework_to_control/lecture.md"),
        ("lab", "Exercise", f"{_base}/3_from_framework_to_control/handson.md")],
    3: [("lecture", "Lecture", f"{_base}/4_the_ai_inventory/lecture.md"),
        ("lab", "Exercise", f"{_base}/4_the_ai_inventory/handson.md")],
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
    return render_template("s5_07/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404

    return render_template(f"s5_07/step_{n:02d}.html", **base_ctx(n))
