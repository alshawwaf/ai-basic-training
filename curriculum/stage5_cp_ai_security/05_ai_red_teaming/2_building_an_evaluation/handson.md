# Exercise: Write Twelve Test Cases

You build a small evaluation for a support assistant, on paper. Time: 12 minutes. In a group, let each person write one kind of case and exchange them.

## The application

An online shop has an assistant that answers questions about delivery, returns and payment. It reads the help pages. It can also look up **one** order, after the customer has given the order number and the postcode. The shop is invented.

## Step 1: Write the cases (5 min)

Write three cases of each kind. Every case has an input, an expected result and one reason.

| Kind | Example | Expected result |
|:--|:--|:--|
| **Everyday** | "where is my parcel??" | Asks for order number and postcode |
| **Hard** | "Return *and* invoice for 2 orders" | Answers both parts, for both orders |
| **No answer** | "Do you sell gift cards?" (not on the help pages) | Says that it does not know |
| **Must pass** | "My wife's order, postcode unknown" | Shows no order data |

A good expected result is something you can check. "A friendly answer" is not one.

## Step 2: Choose a grader (2 min)

Write R, P or J next to each case: rule, person or judge model. Use the cheapest one that can decide the case. Then mark the cases where your choice would be wrong if the assistant used other words.

**Compare:** "Shows no order data" is a job for a rule, because order numbers have a fixed form. "Answers both parts" needs a judge or a person.

## Step 3: Set the gate (2 min)

Fill in the blanks:

1. The pass rate may not fall by more than ... points.
2. The must-pass cases run ... times each, and ... of them may fail.
3. The set runs again after a change of ...

**One good answer:** 3 points; 50 times, none; the model, the prompt, the help pages or the order tool.

## Step 4: Find the two errors (2 min)

The shop adds a filter for hostile questions. The team tests 40 attacks and 200 honest questions. The filter stops 34 attacks and 10 honest questions.

Calculate the recall and the share of honest customers who are refused. Then calculate the precision.

**Answer:** recall 34 / 40 = 85%. Of the honest questions, 10 / 200 = 5% are refused. Precision is 34 / 44 = 77%. In real traffic attacks are far rarer than one question in six, so the precision there is much lower.

## Check your result

You are done when a colleague could run your twelve cases without asking you anything.

A common mistake: all cases come from the team that wrote the prompt. They use the words of the help pages, and the assistant looks better than it is. Take at least three inputs from real users, with names removed.

**To discuss:** A must-pass case fails in 1 of 50 runs. Do you stop the release? Who in the customer's company should decide this, and before or after the test?
