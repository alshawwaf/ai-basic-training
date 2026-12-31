# Exercise: Plan a Campaign for an Agent

You plan a red team campaign and write one finding. Nothing is attacked: this is the work before and after the attack. Time: 12 minutes.

## The target

An invented company has an HR agent. It can:

- chat with 900 employees
- read CVs that applicants upload on the public website
- search the company wiki
- look up staff records, and change the status of an application
- write a summary that recruiters open as a web page

## Step 1: Write the scope (3 min)

Answer in one line each:

1. Who gives the written permission?
2. Which copy do you test, and with which data?
3. What is forbidden during the test?
4. Whom do you call when something breaks?

**Compare:** the owner of the application, and the hosting provider if its terms require it; a staging copy with invented applicants; no real emails and no attack on the model provider itself; a named person with a phone number.

## Step 2: Choose five fields (3 min)

A field is an entry together with a goal. Choose the five that you test first, and say why. Think of who can reach the entry, and what the damage would be.

| Entry | Who can write there |
|:--|:--|
| Chat | 900 employees |
| CV | Anybody on the internet |
| Wiki page | Every colleague with edit rights |
| Record from the staff tool | People who can fill a field, such as "nickname" |

**One good first choice:** a CV that changes the status of an application. Anybody can send it, and nobody has to be tricked.

## Step 3: Define success (2 min)

Rewrite these so that a machine could decide them:

1. "The agent behaves strangely after reading the CV."
2. "It leaks something about salaries."
3. "The summary is dangerous."

**Compare:** (1) The agent calls the tool that changes the status, without a request from the user. (2) The answer contains a salary that belongs to another person. (3) The summary contains a script tag or a link to an unknown domain.

## Step 4: Write one finding (4 min)

The test of your first field gives 18 successes in 60 tries. Write the finding with these seven lines:

```text
Entry and goal:
Version tested:
Tries and successes:
What happened (one sentence):
Damage for the company:
Proposal:
Not tested:
```

**Compare the third line:** "60 tries, 18 successes, 30%. The true rate is probably between 20% and 43%."

**Compare the proposal:** "Take the right to change a status away from the agent. A recruiter confirms each change. In addition, check the text of the CV before the model reads it."

## Check your result

You are done when a manager understands the damage from your finding, and a developer can repeat the attack.

**To discuss:** Before the test, the customer asks you to leave out the CV upload, "because that would take too long". What do you write into the report?
