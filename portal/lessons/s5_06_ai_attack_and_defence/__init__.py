"""
Attackers and Defenders with AI (stage 6, lesson 5)
Flask Blueprint: what AI changes for the attacker and for the SOC.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s5_06",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s5_06"
LESSON_TITLE = "Attackers and Defenders with AI"

STEPS = [
    {"id": 0, "title": "The Attacker's New Tools",
     "sub": "What a fake costs today, and which doors an attack still needs",
     "icon": "copied-face"},
    {"id": 1, "title": "Verify, Do Not Recognise",
     "sub": "Why nobody wins at spotting fakes, and which checks work anyway",
     "icon": "call-back"},
    {"id": 2, "title": "AI in the SOC",
     "sub": "What an assistant takes over, what it misses and who signs",
     "icon": "alert-sieve"},
]

CHALLENGES = {
    0: {
        "q": "A CISO says: \"AI agents now attack companies on their own, so our firewalls and patches are outdated.\" Which half is right, and what do you answer?",
        "a": "The first half has a true core: published reports describe agents that did <strong>most of the work</strong> of an attack, with people choosing targets and approving key steps. The second half is wrong. The same reports name the old ways in: <strong>stolen passwords and unpatched systems</strong>. What changed is the time you have. So ask: \"How many days pass between a disclosed flaw and your protection against it?\"",
    },
    1: {
        "q": "A customer wants to buy a deepfake detector for the help desk that resets passwords by phone. What do you advise?",
        "a": "Repair the process first: the help desk <strong>calls back</strong> on the number in the staff file, or a manager confirms, before any reset. That works against every clone, also next year's. A detector can come on top as a <strong>reason to look closer</strong>. Fakes are rare, so most of its alarms will be honest callers, and it learned from yesterday's fakes. It must never be the check that lets somebody in.",
    },
    2: {
        "q": "After a month with an AI assistant, a SOC reports: \"It closed 18,000 alerts and we had no incident.\" Why does that prove little, and what would you ask for?",
        "a": "An attack that was closed by mistake makes <strong>no noise</strong>, so \"no incident\" can also mean \"nobody noticed\". Ask for a <strong>random sample</strong> of the closed alerts, judged by a person. Two misses in a sample of 200 would mean about 180 among the 18,000. Ask as well for the evidence behind some verdicts: the query, its result and the log lines.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "In a study with 101 people, 12% clicked in ordinary phishing mails and 54% in mails that a model wrote and sent alone. Mails by human experts also reached 54%. What did the model change?",
        "options": [
            "It writes better mails than any human expert",
            "Expert quality no longer needs an expert's working hours",
            "Nothing, because the two results are equal",
            "It made phishing filters useless",
        ],
        "answer": 1,
        "explanation": "The quality is the same, the <strong>price</strong> is not. One attacker can now write a mail with research for each of thousands of targets. Filters that look at links and senders still have the same signals as before.",
    },
    {
        "q": "In the Hong Kong case of January 2024, every other person in the video meeting was fake. Which control would have stopped the 15 transfers?",
        "options": [
            "Endpoint protection on the employee's laptop",
            "A course on how to spot a deepfake",
            "A stronger password for the video service",
            "A call to a colleague on a number from the company directory",
        ],
        "answer": 3,
        "explanation": "No system was broken into, so technical controls had nothing to find. A call on a <strong>number the company chose</strong> reaches the real person, however good the fake is. A course helps little: in studies people do hardly better than a coin toss.",
    },
    {
        "q": "What do the published reports of 2025 and 2026 say about attacks run by AI agents?",
        "options": [
            "Agents did most of the steps, people chose targets and approved key steps, and some results were invented",
            "Agents attack without any person, and they never make a mistake",
            "Agents write phishing mails only",
            "Agents found new kinds of attack that no control can stop",
        ],
        "answer": 0,
        "explanation": "In the campaign that Anthropic described, the model did 80 to 90% of the work. People kept <strong>a few key decisions</strong>, and the model claimed passwords that did not work. The ways in were known ones, so known controls apply.",
    },
    {
        "q": "A supplier's real mailbox has been taken over, and a mail announces a new bank account. Which check finds the fraud?",
        "options": [
            "Reply to the mail and ask whether it is true",
            "Check that the mail passes DMARC",
            "Call the supplier on the number in the contract",
            "Read the text again and look for mistakes",
        ],
        "answer": 2,
        "explanation": "The thief sits <strong>inside</strong> the mailbox. He answers your reply, the mail comes from the real domain, and the text is clean. Only a channel that he does not control helps, and the number has to come from your own records.",
    },
    {
        "q": "An assistant closes 90% of the alerts. What is the most important number to measure besides the hours saved?",
        "options": [
            "How many words its summaries have",
            "How many real attacks are among the closed alerts, found with a random sample",
            "How many alerts it reads in a second",
            "How sure it sounds in its answers",
        ],
        "answer": 1,
        "explanation": "A closed attack leaves <strong>no alarm</strong> behind. It is the missed attack (recall) of the lesson Model Evaluation, and you see it only if a person looks at a random sample. Saved hours are easy to show and say nothing about it.",
    },
    {
        "q": "The assistant is 80% sure that an alert is an attack. For which action may it still <strong>not</strong> act alone?",
        "options": [
            "Isolating the domain controller, because a wrong action stops the whole company",
            "Adding a summary to the ticket",
            "Blocking one unknown domain, because it is easy to undo",
            "Putting the alert at the top of the queue",
        ],
        "answer": 0,
        "explanation": "The confidence is the same for all four, but the <strong>cost of a mistake</strong> is not. In one of five cases the domain controller would go down for nothing. Small actions that can be undone may run alone, and expensive ones wait for a person.",
    },
]

_base = "curriculum/stage5_cp_ai_security/06_attackers_and_defenders"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_the_attackers_new_tools/lecture.md"),
        ("lab", "Exercise", f"{_base}/1_the_attackers_new_tools/handson.md")],
    1: [("lecture", "Lecture", f"{_base}/2_verify_do_not_recognise/lecture.md"),
        ("lab", "Exercise", f"{_base}/2_verify_do_not_recognise/handson.md")],
    2: [("lecture", "Lecture", f"{_base}/3_ai_in_the_soc/lecture.md"),
        ("lab", "Exercise", f"{_base}/3_ai_in_the_soc/handson.md")],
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
    return render_template("s5_06/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s5_06/step_{n:02d}.html", **base_ctx(n))
