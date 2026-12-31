"""
Lesson 5.3 — Protecting the AI Factory
Flask Blueprint for the lesson on the firewall that runs on the network card.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s6_03",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s6_03"
LESSON_TITLE = "Protecting the AI Factory"

STEPS = [
    {"id": 0, "title": "Three Kinds of Traffic",
     "sub": "What moves through one inference service, and who attacks it",
     "icon": "f6-three-paths"},
    {"id": 1, "title": "A Computer on a Card",
     "sub": "The DPU: a network card with its own processor, memory and Linux",
     "icon": "f6-card-computer"},
    {"id": 2, "title": "What Is Inspected",
     "sub": "Three questions for every flow, and what leaves no log",
     "icon": "f6-three-lanes"},
    {"id": 3, "title": "The Firewall on the Card",
     "sub": "Which blades it runs, what IPS costs, and what is missing",
     "icon": "f6-firewall-card"},
    {"id": 4, "title": "Managing Many Tenants",
     "sub": "One Domain per tenant, and separate paths for policy, identities and logs",
     "icon": "f6-tenant-domains"},
    {"id": 5, "title": "Zero Touch",
     "sub": "One file: how a gateway enrolls itself, and where it can stop",
     "icon": "f6-handoff-file"},
    {"id": 6, "title": "Rules, Limits and Questions",
     "sub": "A policy per threat, what this firewall does not do, and what customers ask",
     "icon": "f6-rules-questions"},
]

CHALLENGES = {
    0: {
        "q": "A customer says: 'We will scan every model when it enters the registry, so the supply chain is safe.' Which half of the threat is still open?",
        "a": "The scan looks at what comes <strong>in</strong>. It does nothing about weights that go <strong>out</strong>. A stolen model leaves on the same path in reverse, or on a new connection to the outside. You need rules for that direction too: the repository may answer but not call, and the servers may reach only named networks.",
    },
    1: {
        "q": "A customer has 200 servers with BlueField-3 and wants the firewall on all of them. What do you ask before you say yes?",
        "a": "First: <strong>in which mode are the cards?</strong> In NIC mode the Arm cores are off, and no firewall can run on the card. Then ask about the parts around it: the PCIe slot, the optical modules and the switch ports, because the narrowest one sets the speed. The B3220 and the B3240 also need an 8-pin power cable. Each of these can stop or limit a project before the firewall does anything.",
    },
    2: {
        "q": "A customer shows you an empty log and says: 'No server-to-server traffic, so nothing to inspect.' What else could the empty log mean?",
        "a": "The traffic may be there and <strong>not reach the firewall</strong>. It may use the GPU fabric, which never crosses the card. It may use a channel or a workload that was not chosen at install time. Or Traffic Selection sends it past the firewall, as it does with RoCEv2 by default when hardware acceleration is on. Bypassed traffic leaves no log. Read the mode and the rules the gateway was deployed with.",
    },
    3: {
        "q": "A customer needs 40 Gbps per server and also wants IPS on every card. What do you answer?",
        "a": "The two wishes pull against each other. Check Point publishes 40 Gbps per DPU for firewall throughput and <strong>3.3 Gbps for threat prevention</strong> (December 2026), and names no test conditions. With IPS on, hardware acceleration does not apply. So ask which servers really need IPS and what they pull. Then test with the customer's own traffic on their own hardware.",
    },
    4: {
        "q": "The Group Policy Controller of one tenant goes down. What stops working, and what goes on?",
        "a": "Follow the paths. New workload <strong>identities</strong> pass through the GPC, so they stop reaching the gateways, and a new pod may not be recognised by its label. <strong>Policy and logs do not pass through the GPC</strong>: they run directly between the Domain and each gateway, so those paths stay open. This follows from the three paths. For the exact behaviour in a failure, check the vendor's documentation.",
    },
    5: {
        "q": "A tenant leaves and sends the servers back. The firewall was removed from the cards. What is still open?",
        "a": "The removal runs on the card, so check the Domain too. The <strong>gateway object</strong> may still be there. Copies of the handoff file may still exist, and the <strong>API key</strong> in them works until somebody replaces it. Remove the object, replace the key and delete the copies.",
    },
    6: {
        "q": "You write the east-west rule as Accept with Log. A colleague says: 'That blocks nothing, so it is useless.' What do you answer?",
        "a": "It gives the customer something new: <strong>a record of which server talks to which</strong>. Nobody can write a strict east-west policy on the first day, because nobody knows what is normal. A strict rule that is wrong stops the service. So you record first, then name what is normal, then close the rest. The colleague is right about one thing: without a date for the last phase, the open rule stays for years.",
    },
}

# ── Quiz ──

QUIZ = [
    {
        "q": "A customer runs one large model across many GPUs. Which of this traffic does a firewall on the network card <strong>never</strong> see?",
        "options": [
            "The KV cache on its way from a prefill server to a decode server over the data center network",
            "The model weights that a new replica pulls from the registry",
            "The data that GPUs exchange with each other over the GPU fabric",
            "The answer that streams back to the client",
        ],
        "answer": 2,
        "explanation": "The GPUs have their own fabric, and it does not pass the network card. The other three enter or leave a server through its card, so they can be inspected there. Say this limit yourself before the customer finds it.",
    },
    {
        "q": "During the install you choose <strong>Specific workload</strong> for channel 0 and name one worker. What about the other two workers on that host?",
        "options": [
            "Their traffic is not steered into the channel, so the firewall never sees it",
            "They are inspected too, but without a log",
            "They are blocked until you add a rule for them",
            "They are inspected in hardware and not in software, so nothing about them is logged",
        ],
        "answer": 0,
        "explanation": "The choice is made once per channel at install time. Entire workload uses the host's interface, for example <code>pf0hpf</code>, and the whole channel goes through the firewall. Specific workload uses the Virtual Function and the address of one worker, and only that traffic is inspected.",
    },
    {
        "q": "Hardware acceleration is switched on. When does the card forward a connection in hardware?",
        "options": [
            "Always, because the card is faster than its Arm cores",
            "When IPS has finished with the first packets",
            "For every TCP and UDP connection over IPv4 and IPv6, whichever blades are switched on",
            "When the Firewall is the only blade, the connection is TCP or UDP over IPv4, and the policy has accepted it",
        ],
        "answer": 3,
        "explanation": "All conditions must be true. The firewall checks the start of the connection in software, and the policy decides. By default the card takes over after 10 MB. With a second blade on, for example IPS, the card takes nothing over.",
    },
    {
        "q": "You change a rule and install the policy only on the object of the Group Policy Controller (GPC). What happens?",
        "options": [
            "The GPC sends the new policy to all gateways of the tenant",
            "The gateways still enforce the old policy, because the GPC does not distribute policy",
            "The GPC keeps the policy and hands it to each gateway the next time that gateway restarts",
            "The gateways lose their identities until the next install",
        ],
        "answer": 1,
        "explanation": "The GPC shares <strong>identities</strong>, not policy. Every gateway gets its policy directly from its Domain. Select the GPC and each gateway when you install. The GPC needs an install only for its own identity settings.",
    },
    {
        "q": "The handoff file has two mistakes: the fingerprint is wrong and the API key is wrong. Which one stops the enrollment, and what does that protect?",
        "options": [
            "The API key, because it is the credential. It protects the Domain from an unknown gateway",
            "Both at the same time, because they are sent together. It protects the log",
            "The fingerprint, because the gateway checks the server before it sends anything. It protects the API key",
            "Neither. The gateway enrolls, and both mistakes show at the last stop, the policy",
        ],
        "answer": 2,
        "explanation": "Trust works in two directions, and the order matters. First the gateway checks the server with the fingerprint. Only then does it use the API key. A wrong fingerprint stops the process before the credential leaves the card.",
    },
    {
        "q": "During maintenance a gateway was deployed with the Traffic Selection mode <strong>bypass</strong>. What will the log show for that time?",
        "options": [
            "Nothing for the traffic across the card, because bypassed traffic is not inspected and not logged",
            "All connections, each marked as accepted without inspection, so you can still count them",
            "Only the connections that a rule would have dropped",
            "Only RoCEv2 traffic on UDP port 4791",
        ],
        "answer": 0,
        "explanation": "In bypass mode nothing goes to the firewall: no inspection, no log, no enforcement. The gateway also knows nothing afterwards about connections that opened in that time. So write down when the mode was on, because the log cannot tell you later.",
    },
]

_base = "curriculum/stage6_ai_factories/03_protecting_the_ai_factory"

MATERIALS = {
    0: [("lecture", "Three Kinds of Traffic", f"{_base}/1_three_kinds_of_traffic/lecture.md")],
    1: [("lecture", "A Computer on a Card", f"{_base}/2_a_computer_on_a_card/lecture.md")],
    2: [("lecture", "What Is Inspected", f"{_base}/3_what_is_inspected/lecture.md")],
    3: [("lecture", "The Firewall on the Card", f"{_base}/4_the_firewall_on_the_card/lecture.md")],
    4: [("lecture", "Managing Many Tenants", f"{_base}/5_managing_many_tenants/lecture.md")],
    5: [("lecture", "Zero Touch", f"{_base}/6_zero_touch/lecture.md")],
    6: [("lecture", "Rules, Limits and Questions", f"{_base}/7_rules_limits_and_questions/lecture.md")],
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
    return render_template("s6_03/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s6_03/step_{n:02d}.html", **base_ctx(n))
