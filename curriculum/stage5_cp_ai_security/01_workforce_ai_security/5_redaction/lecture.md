# Redaction in Action

A support engineer wants help with an angry email. The email contains the customer's name, her account number and a complaint about a late delivery. The model needs the complaint. It does not need the name or the number. Redaction removes the second part and keeps the first, so the work goes on without the secret.

## What the model receives

The user types this:

> Hi Claude, please review my login script. It signs in with the password EXAMPLE-PASSWORD and the API key sk-EXAMPLE-NOT-A-KEY

After redaction, the AI service receives this:

> Hi Claude, please review my login script. It signs in with the password [REDACTED] and the API key [REDACTED]

The review still works. The model sees that the script holds two secrets in plain text, and it can say so. It never sees the values. You know this idea from databases, where masking hides the card number and leaves the rest of the row.

The exact replacement depends on the product and its version. The Check Point guide says that sensitive information is "removed or masked". A label that names the kind of value helps the model more than an empty gap, and a number helps it further: with [NAME_1] and [NAME_2] it can still tell two people apart.

## When redaction is the wrong choice

Redaction fits when the task does not depend on the hidden value. Compare:

| Request | Does it survive redaction? |
|:--|:--|
| "Make this email more polite" | Yes, names do not matter |
| "Find the bug in this function" | Mostly, if only the secrets go |
| "Which of these two salaries is fairer?" | No, the numbers are the question |
| "Summarise this patient's history" | Partly, dates and values are the content |

In the last two cases the answer loses most of its value, and a user who gets poor answers looks for another way. Better choices are Ask with a logged reason, invented values in place of the real ones, or a model that runs in your own data centre.

## Where values slip through

Redaction can only remove what detection has found. Each gap in detection is a gap here too.

- **Names and context.** "The CFO's daughter applied for the job in Leeds" holds no pattern, yet it identifies someone.
- **Other spellings.** An ID number with spaces in place of hyphens can miss a pattern that expects hyphens.
- **Files.** The guide states that Redact is not supported for files. Ask or Prevent has to cover uploads.
- **Pasted text.** The rule form offers Redact without excluding paste, but the event list names no Redact for pasted text. Test it before you promise it.
- **Other control points.** The R82.20 gateway knows Drop, Ask and Inform, and Claude's Inference Hooks answer only allow or deny. Neither rewrites a prompt.

The scanner in Explore makes the first two gaps visible. It uses a handful of patterns. Type a name in an unusual place, or change the form of a number, and watch it pass.

## Redacted is not anonymous

Removing the name does not always hide the person. "The only female pilot at our Leeds office" is a name in other words. Under the GDPR, data that can be linked back to a person with extra information is still personal data. So redaction lowers the risk, but it does not end the duty to protect the data.

> **Security angle:** Redaction protects the prompt, not the secret. If a user pastes a working key and the product masks it, the AI service did not get it. But the key sits in a script, in a clipboard and perhaps in a chat with a colleague. Treat the event as a hint: find out where the key is stored in plain text and move it into a vault.

<!-- -->

> **Takeaway:** Redact when the task works without the value. When the value is the task, ask, stop or use another tool.
