"""
Lesson 4.5: Tool Calling and Agents
Flask Blueprint for the lesson on tools, the agent loop, MCP servers, memory and teams of agents.
"""

from flask import Blueprint, render_template

bp = Blueprint(
    "s4_05",
    __name__,
    template_folder="templates",
)

LESSON_ID = "s4_05"
LESSON_TITLE = "Tool Calling and Agents"

# -- Step metadata -----------------------------------------------------------

STEPS = [
    {"id": 0, "title": "Tool Calling",
     "sub": "The model writes a request, your program carries it out",
     "icon": "tool-request"},
    {"id": 1, "title": "The Agent Loop",
     "sub": "Ask, act, read, repeat, and know when to stop",
     "icon": "loop-gate"},
    {"id": 2, "title": "A Server for Tools (MCP)",
     "sub": "Build a tool once, and let every application use it",
     "icon": "tool-socket"},
    {"id": 3, "title": "Memory and Context",
     "sub": "Choose what the model reads, because it remembers nothing",
     "icon": "context-notes"},
    {"id": 4, "title": "Several Agents",
     "sub": "When helpers pay off, and when a fixed workflow wins",
     "icon": "agent-team"},
]

CHALLENGES = {
    0: {
        "q": "A colleague writes a tool <code>run_query(sql)</code> with the description <em>Runs a query on the log database</em>. The agent now answers every question about logs. What would you change before it goes to a customer?",
        "a": "The tool can do <strong>everything the database account can do</strong>, also delete. A check of the arguments only sees a valid string. Offer <strong>narrow tools</strong> instead, such as <code>search_firewall_log(ip, hours)</code>, and let your code build the query. Give the account the right to read only these tables. Then improve the descriptions: what each tool returns, when to use it, and what it does not know.",
    },
    1: {
        "q": "An agent has a limit of 10 turns. On Monday it closed 40 tickets, and in 6 of them it stopped at the limit. The report says: <em>40 tickets handled, no incident found.</em> What is wrong with this sentence, and what do you change?",
        "a": "In 6 tickets nobody knows whether there was an incident. The agent <strong>was stopped</strong>, it did not finish. Pass on <strong>the reason for the stop</strong> and what was checked, and send these tickets to a person. Then look at the 6 runs: did a tool fail, did the agent repeat itself, or was the task too large? Only the last reason is a case for a higher limit.",
    },
    2: {
        "q": "Your customer has 5 AI applications and 8 internal tools. How many connections do they need without and with a common protocol? And what does the protocol <em>not</em> give them?",
        "a": "Without it up to <strong>5 × 8 = 40</strong>, with it <strong>5 + 8 = 13</strong>. MCP describes how to list and call tools. It does not decide <strong>who may call them</strong>, it does not prove that a description is honest, and it does not limit what a tool can do. Identity, approval and a list of permitted servers are still work for the customer.",
    },
    3: {
        "q": "An agent keeps notes about customers. One note says: <em>The customer wants no blocking on the guest network.</em> It has no date and no source. The agent finds it every time and never suggests blocking. What do you do with this note, and with the next hundred?",
        "a": "Take it out until somebody confirms it. Then store every note with <strong>its source, its date and an end date</strong>, and show the source next to the answer. A note that <strong>switches a protection off</strong> should need an approval, like a change to a rule base. Let the agent propose such notes, but do not let it save them alone. A search finds the closest text, not the true one.",
    },
    4: {
        "q": "A vendor offers an agent for phishing mails. It works through 12 steps, and each one is right in 97% of the cases. The vendor says: <em>97% accuracy.</em> What do you calculate, and what do you ask?",
        "a": "If every step counts and mistakes are independent, all 12 are right in <strong>0.97<sup>12</sup> = 69%</strong> of the cases. So ask what the 97% stand for: one step, or the final verdict? Which steps are <strong>checked by code</strong>, and what happens after a detected mistake? And which actions wait for a person? With a check that finds every mistake and one more try, the same chain reaches about 99%.",
    },
}

# ── Quiz ────────────────────────────────────────────────────────────────────

QUIZ = [
    {
        "q": "A model answers with <code>{\"tool\": \"block_ip\", \"arguments\": {\"ip\": \"192.0.2.80\"}}</code>. What has happened to the address at this moment?",
        "options": [
            "It is blocked, because the call is valid JSON",
            "It is blocked for the time of the conversation",
            "Nothing, until a program checks the call and runs it",
            "Nothing, because models cannot name functions",
        ],
        "answer": 2,
        "explanation": "A tool call is text. The model asks, and your program decides. That is why the check belongs into the program: does the tool exist, do the arguments fit, and may this action run without a person?",
    },
    {
        "q": "An agent often picks the wrong one of two similar tools. What do you repair first?",
        "options": [
            "The descriptions: what each tool does, when to use it, and what it cannot do",
            "The turn limit, so that the agent can try both",
            "The Python code inside the two functions",
            "The temperature of the model",
        ],
        "answer": 0,
        "explanation": "The model never sees your code. It chooses by name, description and parameters. A higher turn limit pays for the wrong call and hides the reason.",
    },
    {
        "q": "The log server is down. Which result should the tool give to the agent?",
        "options": [
            "An empty text, so that the agent goes on",
            "No result, and the program ends",
            "The last result that worked, without a remark",
            "An error text that says what failed and what to try",
        ],
        "answer": 3,
        "explanation": "An empty result looks like <em>no logins found</em>, and an old one looks like the truth. An error in words lets the model try another way or say what it could not check. If it repeats the same call, the stop rule of your loop ends the run.",
    },
    {
        "q": "What does the Model Context Protocol standardise?",
        "options": [
            "How a model is trained to use tools",
            "How applications find and call tools that a server offers",
            "Which tools an agent may use at a company",
            "How several agents share one memory",
        ],
        "answer": 1,
        "explanation": "A client asks a server with <code>tools/list</code> what it offers, and uses it with <code>tools/call</code>. So a tool is built once for many applications. Who may use it is a decision of the company, and it needs identity and rules besides the protocol.",
    },
    {
        "q": "At 22:05 an operator told the agent never to isolate <code>web-07</code>. At 03:40 it suggests exactly that. What is the most likely reason?",
        "options": [
            "The program dropped the old message to stay within the window",
            "The model learned something else during the night",
            "The model decided that the rule was wrong",
            "The context window was larger than the conversation",
        ],
        "answer": 0,
        "explanation": "The model only knows what stands in the current call. If the program removes old messages to save room, the rule is gone. Save such sentences as notes, word for word, and put them into every call.",
    },
    {
        "q": "Every morning a system fetches new CVEs, compares them with an asset list and writes a summary. The steps never change. Which design do you start with?",
        "options": [
            "An orchestrator with one helper for each CVE",
            "One agent that finds its own way every day",
            "A fixed workflow, with the model only for the summary",
            "Two agents that check each other",
        ],
        "answer": 2,
        "explanation": "You can draw the steps in advance, so code can run them. That is cheaper, repeatable and easier to test. An agent is worth its price if the next step depends on what the last one found.",
    },
]

# -- Course materials mapping ------------------------------------------------

_base = "curriculum/stage4_genai/05_agents"

MATERIALS = {
    0: [("lecture", "Lecture", f"{_base}/1_tool_calling/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/1_tool_calling/handson.md"),
        ("solution", "Solution", f"{_base}/1_tool_calling/solution_tool_calling.py")],
    1: [("lecture", "Lecture", f"{_base}/2_agent_loop/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/2_agent_loop/handson.md"),
        ("solution", "Solution", f"{_base}/2_agent_loop/solution_agent_loop.py")],
    2: [("lecture", "Lecture", f"{_base}/3_mcp_server/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/3_mcp_server/handson.md"),
        ("solution", "Solution", f"{_base}/3_mcp_server/solution_mcp_server.py")],
    3: [("lecture", "Lecture", f"{_base}/4_memory_and_context/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/4_memory_and_context/handson.md"),
        ("solution", "Solution", f"{_base}/4_memory_and_context/solution_memory_and_context.py")],
    4: [("lecture", "Lecture", f"{_base}/5_several_agents/lecture.md"),
        ("lab", "Hands-on Lab", f"{_base}/5_several_agents/handson.md"),
        ("solution", "Solution", f"{_base}/5_several_agents/solution_several_agents.py")],
}


# -- Helper ------------------------------------------------------------------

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


# -- Routes ------------------------------------------------------------------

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
    return render_template("s4_05/index.html",
                           steps=STEPS, lesson_id=LESSON_ID,
                           lesson_title=LESSON_TITLE,
                           url_prefix=f"/lesson/{LESSON_ID}")


@bp.route("/step/<int:n>")
def step(n):
    if n < 0 or n >= len(STEPS):
        return "Step not found", 404
    return render_template(f"s4_05/step_{n:02d}.html", **base_ctx(n))
