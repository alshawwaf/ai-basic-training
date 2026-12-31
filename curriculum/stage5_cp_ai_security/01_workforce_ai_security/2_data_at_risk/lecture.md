# Data at Risk

"Can you check the notice period in Maria Keller's contract?" There is no card number and no password in this sentence, yet it names a person and hints at a dismissal. A control has to decide in a moment whether such a prompt is sensitive. That decision is classification, the task you know from stage 1, on text instead of columns.

## What counts as sensitive

A policy does not start with tools. It starts with the kinds of data that would hurt if they left the company:

| Kind | Example in a prompt | Why it hurts |
|:--|:--|:--|
| **Personal data** | Names, birth dates, ID numbers | Privacy law, harm to the person |
| **Credentials** | Passwords, keys, tokens | Direct access, usable at once |
| **Source code** | An internal function | Intellectual property, hidden weaknesses |
| **Financial data** | Unpublished results, salaries | Insider trading, trust |
| **Health data** | A diagnosis with a name | Strict law, such as HIPAA in the US |
| **Business secrets** | An acquisition before it is public | Loss of a deal |

One prompt can belong to several kinds. "Review this function, it signs in with my password" is source code and credentials together. In stage 1 each row had one label. Here a text can have none, one or many, which is called multi-label classification.

## Two ways to recognise it

**By form.** Many sensitive values have a fixed shape. A US social security number is written as three, two and four digits. The product calls such definitions data types and offers patterns, keywords, dictionaries, weighted words, templates and file attributes. They are fast, and you can explain every hit.

**By meaning.** The sentence about Maria Keller has no fixed shape. For this case the product has *context data types*, which use AI to judge the meaning of the text. They work on typed and pasted text, not on files ([data types](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/data_types/data_types_classification.html)).

Use both. A pattern finds the ID number in a long table. A context type finds the sentence that no pattern describes.

## Why false alarms decide the project

You know precision and recall from the lesson Model Evaluation. They return here with a practical twist, because sensitive prompts are rare.

Take 1,000 prompts a day, of which 4% are risky: 40 prompts. Suppose a detector finds 90% of them and wrongly flags 5% of the harmless ones. These two rates are invented for the example.

| | Prompts | Flagged |
|:--|:--|:--|
| Risky | 40 | 36 |
| Harmless | 960 | 48 |

There are 84 alarms, and 48 of them are wrong. Precision is 36 out of 84, or 43%. A detector that sounds good on paper interrupts more honest users than careless ones. This is why you first watch a rule and then enforce it.

The matching threshold is one way to tune this. It sets how many hits are needed before a rule fires. One phone number may be a signature. Fifty of them are a customer list.

> **Security angle:** When a prompt holds a name and a working access key, deal with the key first. A key opens a door at once, for whoever holds it, while misuse of a name takes more effort. Blocking the next prompt does not repair the first: the key has to be revoked and replaced, and the cloud logs checked for its use.

<!-- -->

> **Takeaway:** Patterns find what has a form, AI finds what has a meaning, and both produce false alarms. Measure the alarms before you let a rule stop people.
