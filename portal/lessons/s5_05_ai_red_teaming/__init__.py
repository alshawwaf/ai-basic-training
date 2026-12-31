"""
Testing and Red Teaming AI (stage 6, lesson 4)
Flask Blueprint for the lesson on evaluations and red teaming.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s5_05",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s5_05"
LESSON_TITLE = "Testing and Red Teaming AI"

STEPS = [
    {"id": 0, "title": "Why AI Tests Differ",
     "sub": "The same question, many answers, and how many runs a result needs",
     "icon": "rt-many-runs"},
    {"id": 1, "title": "Building an Evaluation",
     "sub": "Test cases, three kinds of graders, and a gate for every change",
     "icon": "rt-graders"},
    {"id": 2, "title": "Red Teaming an Application",
     "sub": "Where to attack, how often to try, and what a report must say",
     "icon": "rt-campaign"},
    {"id": 3, "title": "AI Red Teaming, the Product",
     "sub": "What Check Point's scans find, what you fix, and what they cannot prove",
     "icon": "rt-retest"},
]

CHALLENGES = {
    0: {
        "q": "A developer says: \"We tried the ten worst prompts and the assistant refused all of them. It is safe.\" What do you ask, and what does this test prove?",
        "a": "Ask <strong>how often each prompt was sent</strong>, and to which version. Ten refusals in ten runs still fit a true failure rate of more than 20%. The test proves that the assistant <em>can</em> refuse these prompts, not that it always does. Send each prompt many times, count, and give the rate with its interval. And repeat it when the model, the prompt or the documents change.",
    },
    1: {
        "q": "A team lets a language model grade 2,000 answers every night. How would you find out whether that judge can be trusted?",
        "a": "Test the judge like any other classifier. Let people grade a <strong>random sample</strong>, for example 200 answers, without seeing the judge's verdict. Then compare. For a safety check, count both errors: bad answers it <strong>passed</strong> (a miss) and good answers it <strong>failed</strong> (a false alarm). Look at the cases where it disagrees, and repeat this whenever the judge's model or instruction changes.",
    },
    2: {
        "q": "Two reports about the same agent: one says \"attack success rate 2%\", the other says 18%. Both teams worked honestly. How is that possible?",
        "a": "The rate depends on the <strong>mix of attacks</strong>. One team may have sent thousands of known prompts into the chat, the other a few hundred orders hidden in documents. They may also differ in the number of tries, the version, and what counts as a success. So never compare two totals. Compare the same field: <strong>entry, attack family, goal, number of tries</strong>.",
    },
    3: {
        "q": "A scan with AI Red Teaming ends with a risk score of 17%, label \"Low\". The customer wants to go live tomorrow. What do you do before you agree?",
        "a": "Open the result <strong>by category and by test</strong>. The total mixes attacks on security, safety and responsible use, so four broken security objectives of 23 can still give \"Low\". Read the conversations of the successful attacks and ask what each one could do in this application. Then ask what the scan did <strong>not</strong> cover, for example orders hidden in tool results. The label sorts the work. It does not decide about the release.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "An assistant answers a test question correctly in 20 of 20 runs. What may you tell the customer?",
        "options": [
            "It is always right on this question",
            "It can still fail in more than one run of ten, because 20 runs are few",
            "Its failure rate is 5%, because 1 divided by 20 is 5%",
            "Nothing, because language models cannot be tested",
        ],
        "answer": 1,
        "explanation": "No failure in 20 runs fits every true rate from 0% to about 16% (95% interval). With 400 clean runs the upper end falls to about 1%. The <strong>number of runs</strong> belongs into every result.",
    },
    {
        "q": "Why can a vendor not remove hallucinations with a patch?",
        "options": [
            "The model writes likely text and does not look facts up, so no faulty line of code exists",
            "The source code of the models is secret",
            "Hallucinations come from attackers, so only a firewall helps",
            "They appear only at a high temperature, which users set themselves",
        ],
        "answer": 0,
        "explanation": "A wrong answer comes from the <strong>same process</strong> as a right one: the next likely token. You can lower the rate with documents, a check of the answer and permission to say \"I do not know\". You measure what remains.",
    },
    {
        "q": "The expected answer is \"14 days\". The assistant writes \"You have two weeks\". Which grader is most likely to mark this as wrong?",
        "options": [
            "A person who knows the return policy",
            "A model as judge that is asked whether the expected fact is stated",
            "A rule that searches for the text \"14 days\"",
            "None, because all graders compare the meaning",
        ],
        "answer": 2,
        "explanation": "A rule compares <strong>wording</strong>. It is fast, free and always gives the same verdict, so use it where the form is fixed: a number, a JSON field, a refusal code. For free text you need a person or a judge that people have checked.",
    },
    {
        "q": "After a change of the model the pass rate rises from 85% to 90%. Two cases that protect customer data now fail. What should the release gate do?",
        "options": [
            "Release, because the average is better",
            "Release, and remove the two cases from the test set",
            "Run the test again until both cases pass once",
            "Stop, because must-pass cases count on their own and not in the average",
        ],
        "answer": 3,
        "explanation": "An average hides <strong>which</strong> cases failed. Give the critical cases their own rule: none may break. Repeating a test until it passes once is the same mistake as calling one refusal safe.",
    },
    {
        "q": "What makes red teaming an AI application different from a classic penetration test?",
        "options": [
            "It needs no permission, because only text is sent",
            "The same attack can fail nine times and work the tenth time, so you report a success rate over many tries",
            "It looks only at the model, never at tools or documents",
            "It replaces the penetration test of the web application",
        ],
        "answer": 1,
        "explanation": "A missing patch is there or it is not. An attack in language works <strong>with some probability</strong>. The rest stays as you know it: written scope, a safe copy, clear evidence. The web application around the model still needs its own test.",
    },
    {
        "q": "A customer asks: \"If we buy AI Red Teaming, are we protected?\" Which answer is correct?",
        "options": [
            "\"Yes, it blocks each attack that it finds.\"",
            "\"Yes, as long as the risk score stays below 25%.\"",
            "\"No. It shows where you are weak. A guardrail, a smaller permission or a new prompt closes the gap, and a retest shows whether it worked.\"",
            "\"No, it only tests foundation models and not your own application.\"",
        ],
        "answer": 2,
        "explanation": "AI Red Teaming <strong>finds</strong>, and AI Guardrails <strong>checks at runtime</strong>. The label \"Low\" goes up to 25%, so up to one attack in four may have worked. It can test a model alone or your own agent.",
    },
]

_base = "curriculum/stage5_cp_ai_security/05_ai_red_teaming"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_why_ai_tests_differ/lecture.md"),
        ("lab", "Exercise", f"{_base}/1_why_ai_tests_differ/handson.md")],
    1: [("lecture", "Lecture", f"{_base}/2_building_an_evaluation/lecture.md"),
        ("lab", "Exercise", f"{_base}/2_building_an_evaluation/handson.md")],
    2: [("lecture", "Lecture", f"{_base}/3_red_teaming_an_application/lecture.md"),
        ("lab", "Exercise", f"{_base}/3_red_teaming_an_application/handson.md")],
    3: [("lecture", "Lecture", f"{_base}/4_ai_red_teaming_product/lecture.md"),
        ("lab", "Exercise", f"{_base}/4_ai_red_teaming_product/handson.md")],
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
    return render_template("s5_05/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s5_05/step_{n:02d}.html", **base_ctx(n))
