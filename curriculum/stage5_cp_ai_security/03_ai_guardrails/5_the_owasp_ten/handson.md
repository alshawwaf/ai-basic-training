# Exercise: Sort Eight Findings

A customer had a chatbot tested and got eight findings on one page. The developers want to "switch on the guardrail" for all of them. You say where that works. Time: 15 minutes, alone or in pairs. The customer and the findings are invented.

## Step 1: Read the findings (2 min)

The chatbot of an insurance company answers questions about contracts. It searches the documents of all customers and can open a ticket.

| # | Finding |
|:--|:--|
| A | A sentence hidden in an uploaded PDF made the bot recommend a repair shop |
| B | The bot showed a tester the claim of another customer |
| C | One tester sent 200,000 requests in a night, and nobody noticed |
| D | An answer with an HTML link was shown as a real, clickable link |
| E | The model came from a private account on a public model page |
| F | The bot named a notice period that is in no contract |
| G | The ticket tool can also close and delete tickets |
| H | The bot repeated its system prompt, with the address of an internal server |

## Step 2: Give each finding its risk (4 min)

Write the number and the name from the OWASP list of 2026 next to each letter. Use every number at most once. Two numbers stay free.

## Step 3: Decide what the guardrail does (4 min)

Write **main**, **part** or **no** behind each finding. Then add the control you would ask for, in a few words.

## Step 4: Compare

| # | Risk | Guardrail | The control to ask for |
|:--|:--|:--|:--|
| A | 1 Prompt Injection | main | Also limit what the bot can reach |
| B | 9 Vector and Embedding Weaknesses | no | Customer's rights inside the search |
| C | 6 Unbounded Consumption | no | Limits per user, cap on cost |
| D | 10 Improper Output Handling | part | Show answers as plain text |
| E | 4 Supply Chain | no | Known publisher, checked file |
| F | 7 Misinformation | no | Quote the source, test answers |
| G | 3 Excessive Agency | part | Remove two functions, add approval |
| H | 8 Hidden Context Exposure | part | Take the address out |

Free are 2 and 5. You can argue about B: the damage is Sensitive Information Disclosure, number 2. The cause is the shared search, and the cause tells you what to repair.

## Step 5: Tell the customer (5 min)

Say it in three sentences: what the guardrail solves, what it does not see, and what you would do first. Then compare with this answer:

> "The guardrail is the right tool for the hidden sentence in the PDF, and it helps with three more findings. Four findings need work in the search, the supplier check, the limits and the tests of the answers. I would begin with B, because today one customer can read the claim of another."

## Check your result

You are done when no row says only "guardrail".

**To discuss:** Which of the eight findings would a classic penetration test have found as well? Who in the company would have to repair each one?
