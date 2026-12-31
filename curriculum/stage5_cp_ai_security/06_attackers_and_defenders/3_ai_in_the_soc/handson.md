# Exercise: Plan a Fair Trial of a SOC Assistant

A customer wants to test an AI assistant for four weeks. You write the plan that makes the result believable, whatever it is. Time: 15 minutes. You need paper and a calculator.

## The customer

An invented insurance company has 800 alerts a day and 4 analysts. Last month a person opened about a quarter of the alerts. The vendor promises "90% less work".

## Step 1: Measure before

Write down four numbers that the customer must know **before** the trial starts:

1. Time from the alert to a verdict
2. Hours of analyst work a day
3. Attacks found
4. Actions that had to be undone

If one of them is unknown, plan a week to measure it. Without it, no result can be judged.

## Step 2: Let it watch first

In weeks 1 and 2 the assistant gives verdicts and changes nothing. The analysts work as before. Afterwards you compare both verdicts for the alerts that a person opened.

## Step 3: Find its misses

The assistant closes 700 alerts a day. Nobody can check all of them, so take a random sample. The trial has 10 working days left, and an analyst needs 4 minutes for each check.

Work out: how many hours a day does a sample of 5% cost? In 10 days, how many closed alerts has a person seen? If 7 of them were real attacks, how many do you expect among **all** the alerts it closed?

## Step 4: Sort the actions

Put each action into one of three lanes: **acts alone**, **a person approves**, **a person decides**.

- Add a summary to the ticket
- Block a file hash on all laptops
- Isolate one laptop
- Reset the password of a board member
- Close an alert as harmless
- Take the claims server off the network

Write one reason next to each. Ask what a mistake costs and who can undo it.

## Check your result

**Step 3:** 5% of 700 is 35 alerts, or 140 minutes: about 2 hours and 20 minutes a day. After 10 days a person has seen 350 of 7,000. Seven attacks in 350 are 2%, so expect about **140** among all closed alerts. A small number in a sample is a large one in the queue.

**Step 4**, one good answer:

| Lane | Actions |
|:--|:--|
| **Acts alone** | Add a summary, isolate one laptop at night |
| **A person approves** | Block a hash everywhere, reset the password |
| **A person decides** | Take the claims server offline |

"Close an alert" looks harmless and is not. It is the one action that leaves no trace of its mistake. Allow it only together with the sample from step 3.

You are done when your plan could also show that the assistant is **not** worth it.

**To discuss:** The vendor says: "Our agent is right in 99% of cases." With 800 alerts a day and 5 real attacks among them, what do you ask next?
