# The Full Picture

You tell a CISO that patient data went to a chatbot, and you keep the meeting calm. Time: 15 minutes in pairs. Alone, write down your first sentence for each stage.

## The situation

A healthcare company in the US has 200 doctors. Most of them summarise patient notes with ChatGPT on private accounts. It started six months ago, and the CISO did not know. You have run a trial for 14 days. All figures are invented:

| Finding | Value |
|:--|:--|
| Doctors who use ChatGPT | 194 of 200 |
| Prompts per doctor and day | 8.3 |
| Prompts with patient data | 1,847 |
| Of these, with a full name | 612 |
| Of these, with a diagnosis | 923 |

## Step 1: Prepare the numbers

Work out the total number of prompts: 194 doctors, 8.3 prompts, 14 days. Then divide 1,847 by it. You need both the count and the share, because the CISO will ask for the other one.

## Step 2: Learn two facts

- OpenAI signs the contract that HIPAA requires, a Business Associate Agreement, only for certain products. ChatGPT for Healthcare is one of them. Free and Plus accounts are not ([OpenAI](https://help.openai.com/en/articles/20001069-hipaa-eligible-products-and-functionality)).
- An impermissible disclosure is presumed to be a breach unless a risk assessment shows a low probability of compromise ([45 CFR 164.402](https://www.law.cornell.edu/cfr/text/45/164.402)). The people affected must be told within 60 days of its discovery ([45 CFR 164.404](https://www.law.cornell.edu/cfr/text/45/164.404)).

You do not judge the law. You say that the privacy officer and the legal team should join today.

## Step 3: Play the conversation

One person is the CISO, the other the engineer. Go through five stages:

1. **Show the findings.** Facts first, no adjectives.
2. **Hear the reaction.** The CISO says: "Shut it down, now."
3. **Offer a path.** Stop patient data on private accounts at once. Propose an approved tool with the right contract.
4. **Think of the doctors.** The CISO asks: "How do I take away a tool that saves them an hour a day?"
5. **Close.** Agree on one next step with a name and a date.

Then swap the roles.

## Check your result

The total is about 22,500 prompts, and 8% of them held patient data. A good conversation has these marks:

- The words "breach" and "fine" came from the legal question, not from you as a threat.
- The first measure stops the data, not the doctors.
- The doctors get an approved way to do the same work.
- The meeting ends with a date.

**To discuss:** Which sentence calmed the CISO? Which one made it worse? What would you change if the 200 people were lawyers?
