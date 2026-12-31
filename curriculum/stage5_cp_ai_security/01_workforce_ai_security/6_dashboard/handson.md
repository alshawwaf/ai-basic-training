# Dashboard Deep Dive

You turn a page of numbers into three sentences that a CISO can act on. Time: 10 minutes.

## The numbers

These are 30 days in a company with 2,000 employees. The figures are invented and match the ones in Explore.

| Metric | Value |
|:--|:--|
| Interactions | 47,200 |
| People who used AI | 812 |
| Traffic by tool | ChatGPT 61%, Copilot 24%, Gemini 9%, others 6% |
| Events with sensitive data | 1,340 |
| Redacted | 487 |
| Uploads of source code blocked | 218 |
| Ask dialogs, continued with a reason | 635 |
| Tools nobody knew about | 7 |
| Interactions outside 8 am to 6 pm | 31% |

The last row is not a widget in the product. You would work it out from the events, for example in a SIEM.

## Step 1: Calculate before you write

Fill in the four values:

1. Share of employees who use AI: 812 divided by 2,000.
2. Share of interactions with sensitive data: 1,340 divided by 47,200.
3. Share of the sensitive events that continued after an Ask: 635 divided by 1,340.
4. Interactions per user: 47,200 divided by 812.

## Step 2: Choose one number

Decide which value should make the CISO act. Write down what decision it leads to. If no decision follows from it, choose another one.

## Step 3: Write three sentences

- **Sentence 1, the risk:** what happened, with your number.
- **Sentence 2, the scale:** how large it is, compared with something.
- **Sentence 3, the action:** one step, with an owner and a date.

## Step 4: Cut

Remove every word that the CISO would not repeat to the board. Product names go first. Aim for 60 words in total.

## Check your result

The four values are 41%, 2.8%, 47% and 58. A possible summary:

> "In 30 days, 635 messages with sensitive data went to AI tools after the user confirmed a warning. That is 47% of all sensitive events. By Friday, the security team reads the reasons and proposes which exceptions become a rule."

That is 40 words. Yours may start with the seven unknown tools or with the blocked source code. Both are fine if a decision follows.

**To discuss:** Who in the group led with risk, and who with value? Which version would you send to the head of IT instead? What would you ask before you call the 31% a problem?
