# How Guardrails Work

A guardrail is a second opinion. The model writes answers, and something else decides whether the text may pass. **AI Guardrails** from Check Point is such a check behind an API. The application sends it the text, gets a verdict back and acts on it. You will still meet the old product name, Lakera Guard, in the address of the API and in the documentation.

## One request, one verdict

The application sends the conversation and the ID of a project. The project selects the policy, which says which detectors run and how strict they are.

```python
answer = requests.post(
    "https://api.lakera.ai/v2/guard",
    headers={"Authorization": f"Bearer {guard_key}"},
    json={
        "project_id": project_id,
        "messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": reply},
        ],
    },
).json()

if answer["flagged"]:
    reply = "I cannot help with that."
```

The last two lines matter most. The API only gives an opinion; your code blocks, warns or logs. If nobody reads `flagged`, nothing is protected.

## Where to put the check

Check Point [recommends one call](https://docs.lakera.ai/docs/integration), after the model has answered and before the user sees the answer. It checks the question and the answer together. Always include the answer, because leaked data shows up only there.

A second call before the model is optional. It adds waiting time, but it saves the cost of the model for attacks. It also keeps sensitive text away from a model provider outside the company. Documents are checked when they enter the knowledge base, and web pages at the moment they are read.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_guard_calls.png" alt="A sequence of calls between the user, your application, the model and AI Guardrails. The application gets the answer from the model, sends question and answer to AI Guardrails, receives the verdict and then replies to the user. A dashed arrow marks an optional check before the model."><div class="vis-caption">Read from top to bottom. Every arrow starts or ends at your application: AI Guardrails never talks to the user or the model, so only your code can stop an answer.</div></div>

The call can also come from a gateway. On R82.20, a [Threat Prevention blade](https://sc1.checkpoint.com/documents/R82.20/WebAdminGuides/EN/CP_R82.20_ThreatPrevention_AdminGuide/Content/Topics-TPG/Lakera_AI_Agent_Security.htm) checks the text prompts that your own application sends to a cloud model. It needs an AI Guardrails licence and HTTPS Inspection.

## Four ways to judge a text

| Method | Strong at | Weak at |
|:--|:--|:--|
| **Pattern** | Known phrases, card numbers; very fast | New wording |
| **Classifier** | The same intent in other words | Texts unlike its training data |
| **Meaning**, by a language model or embeddings | Paraphrases, other languages | Slower |
| **Context** | Attacks spread over several messages | Needs the history with every call |

Check Point documents a mix of [machine learning, language models and rule-based filters](https://docs.lakera.ai/docs/defenses). Some open-source tools, such as [Vigil](https://github.com/deadbits/vigil-llm), compare a prompt with stored attacks by cosine similarity, like your RAG search. Check Point does not describe its product in that detail, so do not claim it.

## Strictness is the threshold from stage 1

Each detector is a classifier with a confidence. The [policy level](https://docs.lakera.ai/docs/policies) is the threshold: L1 flags only what is almost certain, L4 flags every suspicion. L4 is the default. A stricter level raises recall and lowers precision, exactly as in the lesson Model Evaluation.

A project also has a [mode](https://docs.lakera.ai/docs/projects). In **Detect** mode `flagged` is always `false`, while the detections still appear in the dashboard. That lets you measure on real traffic. In **Enforce** mode one detector is enough for `true`.

## What it costs in time

These are [documented figures](https://docs.lakera.ai/docs/evaluation-overview); 95% of the calls are at least this fast:

| Text | Attack detector only | Default, 16 detectors |
|:--|:--|:--|
| About 1 page (1,000 characters) | 50 ms | 100 ms |
| About 5 pages (5,000 characters) | 100 ms | 300 ms |

A text that looks like an attack can take longer. With [two-stage detection](https://docs.lakera.ai/docs/prompt-defense) a larger model checks it again, which removes many false alarms. A text that the first check passes does not wait for it.

> **Note:** "Guardrail" has a second meaning. In automation projects it is a limit on what a script may change without approval. Ask which one your customer means.

<!-- -->

> **Security angle:** A project left in Detect mode is the quiet failure. The dashboard fills with detections, everybody feels protected, and each attack still reaches the model. It is an IPS profile set to Detect that nobody moved to Prevent. When a customer says "we have guardrails", ask for the mode first.

<!-- -->

> **Takeaway:** A guardrail gives a verdict, and your application must act on it. Check the question and the answer, and choose the strictness with real traffic.
