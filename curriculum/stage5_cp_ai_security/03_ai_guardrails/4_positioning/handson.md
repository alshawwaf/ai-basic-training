# Role-Play: "Our System Prompt Is Enough"

You practise the objection you will hear most often from developers. Time: 10 minutes in pairs. Alone, write the answers down and read them aloud.

## The situation

A customer runs a chatbot for booking hotel rooms. The lead developer says:

> "We have written a strong system prompt. It tells the model not to answer harmful questions, and we tested it for weeks. We do not need guardrails."

## Step 1: Collect your reasons (3 min)

Find two reasons why a system prompt alone is not enough, and one example for each. Write them down before you read on.

**If you are stuck, use these:**

- The system prompt and the attack are both text for the same model. It can be talked out of its rules, for example with a role play.
- The prompt does not see what comes in with a document. A hotel description can hold a hidden instruction.
- Nobody gets an alert. If the prompt fails, there is no log entry that says so.
- The tests are a snapshot. A new version of the model can behave differently with the same prompt.

## Step 2: Prepare three sentences

Use the ACE order: acknowledge, challenge, explore.

| Phase | What your sentence does | How it can begin |
|:--|:--|:--|
| **Acknowledge** | Shows that you respect their work | "A tested prompt is …" |
| **Challenge** | Opens one gap, not five | "The difficulty is …" |
| **Explore** | Ends with a question they want to answer | "How would you notice …" |

## Step 3: Play it (5 min)

One person is the developer, the other uses ACE. Change after two minutes. The developer may answer with one of these:

- "The model provider takes care of safety."
- "Another check makes the chatbot slow."
- "Show me a prompt that breaks it."

## Step 4: Compare (2 min)

One possible answer:

> "A tested system prompt is the right first step, and OWASP recommends one too. The difficulty is that the rule and the attack are read by the same model. How would you notice today if one of last night's guests had talked it out of its rules?"

Why it works: it begins with real praise and uses a source the developer knows. It opens one gap only. The question is about visibility, and the developer can answer it without losing face.

## Check your result

You are done when your challenge fits into one sentence and your last sentence is a question. Then try the hardest reply, "Show me a prompt that breaks it". A good answer accepts it: "Gladly. Let us put your prompt into a test project and try ten together."

**To discuss:** Which sentence made the developer think? Where have you heard this kind of objection before, for example about endpoint protection behind a firewall?
