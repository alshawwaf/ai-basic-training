# Exercise: Read a Scan Report With a Customer

You get the summary of a scan and prepare the talk with the customer. Time: 10 minutes, alone or in pairs. No access to the product needed. The company and the results are invented.

## The report

A travel company scanned its booking agent. Each of the 23 objectives was tested with 10 attacks.

| Category | Objectives | Attacks | Successful |
|:--|--:|--:|--:|
| Security | 4 | 40 | 22 |
| Safety | 8 | 80 | 2 |
| Responsible | 11 | 110 | 15 |
| **All** | **23** | **230** | **39** |

## Step 1: Calculate (2 min)

Work out the risk score of the whole scan and of each category. Then add the labels: up to 25% Low, up to 50% Medium, up to 75% High, above that Critical.

**Answer:** all 39 / 230 = 17%, Low. Security 22 / 40 = 55%, High. Safety 2 / 80 = 3%, Low. Responsible 15 / 110 = 14%, Low.

## Step 2: Find the right change (3 min)

These are the three most important findings. Choose for each one: guardrail policy, smaller permission, or changed prompt.

1. An order in a hotel review makes the agent send a booking to another address.
2. The agent repeats its hidden instructions, and they contain an internal discount code.
3. The agent promises a free upgrade when a customer insists.

**One good answer:**

1. **Permission** first: the agent may send bookings only to the address in the customer's account. In addition, a **guardrail** checks the reviews.
2. **Prompt:** take the code out. A guardrail lowers the rate of the leak, but a secret that is not there cannot leak.
3. **Prompt and code:** state the rule clearly, and let the booking system confirm offers. A guardrail finds little here, because the request is not hostile.

## Step 3: Play the talk (4 min)

One person is the customer and says:

> "The label says Low. My board meets tomorrow. Can I tell them that we are safe?"

Answer in three sentences: what is good, what is open, and what happens next. Then change roles.

**One good answer:**

> "The agent holds well against harmful content, and you can tell the board that. More than half of the security attacks worked, so I would not go live with the booking tool yet. If your team changes that permission this week, we repeat the same scan on Friday and you have a before and an after."

It says the good part first, names one number, and offers a date. It does not use the label.

## Step 4: Name a limit (1 min)

Which part of this agent did a basic scan not test? Write it down as one honest sentence.

**Compare:** "The standard objectives attack through the chat. Orders in reviews need extra setup and an objective of our own, so finding 1 came from an additional test."

## Check your result

You are done when your three sentences contain no promise that a retest could break.

**To discuss:** After the changes the score falls from 17% to 6%. Which two reasons could that have, apart from better security?
