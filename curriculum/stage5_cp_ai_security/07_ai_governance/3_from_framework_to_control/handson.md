# From Framework to Control

You build one page that a CISO could lay in front of an auditor. One requirement, one control, two halves of evidence. Time: 20 minutes, in pairs if you can: one is the SE, the other the auditor.

## Step 1: Choose a requirement

Take one of these three:

- **A.** "We know which AI is in use." (NIST AI RMF, Govern 1.6)
- **B.** "Logs are kept for at least six months." (EU AI Act, Article 26, for high-risk systems)
- **C.** "The system resists attacks." (EU AI Act, Article 15)

## Step 2: Fill the page

| Line | Your text |
|:--|:--|
| Requirement, with its source | |
| Control: who does what, how often | |
| Evidence from a product | |
| Evidence from a person | |
| Owner, with a role | |
| Date of the next review | |

The control needs a verb and a rhythm. "Discovery" is a feature. "Every Monday the security team compares new entries with the list of owners" is a control.

## Step 3: Let the auditor attack it

The auditor asks these four questions. Answer from your page, without new promises.

1. "Show me an example from last spring."
2. "Who decided that this was acceptable?"
3. "What happened when the result was bad?"
4. "What does this page not cover?"

Common mistake: answering question 1 with a screenshot from today. A dashboard shows now. Evidence shows a date in the past, so plan an export or a retention period.

## Step 4: Write your honest sentence

Complete it in at most 25 words: "Our product gives you ..., and you still have to ..."

## Check your result

A good page for requirement C could say:

- **Control:** the application team orders a red team test before each release, and again after a change of the model.
- **From a product:** two reports of AI Red Teaming, before and after the repair, with the share of attacks that got through.
- **From a person:** the ticket of the repair, and the release signed by the product owner.
- **Not covered:** whether the answers are correct and fair. That needs other tests.

Your page passes if every line has a date or a name, and if question 4 did not surprise you.

This is an exercise, not legal advice.

**To discuss:** Which of the four questions was the hardest? Does your customer keep firewall reviews in a way that AI reviews could copy?
