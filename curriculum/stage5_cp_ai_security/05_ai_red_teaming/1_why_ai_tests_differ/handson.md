# Exercise: Judge Three Test Reports

Three teams tell you that their assistant works. You decide what each report really proves. Time: 8 minutes, with a pencil. The teams and their numbers are invented.

## Step 1: Read the reports

| Team | What they say |
|:--|:--|
| **A: Travel desk** | "We asked our 5 most important questions once each. All 5 were right." |
| **B: Bank** | "We asked 100 different questions, 4 times each. 380 of 400 answers were right." |
| **C: Hospital** | "Version 2 is better: 18 of 20 right. Version 1 had only 16 of 20." |

## Step 2: Write down the rate and the runs

For each team, note the measured failure rate and the number of runs. For team C, do it for both versions.

Then use the rule of thumb from the lecture for a test without a failure: the true rate can still be about 3 divided by the number of runs. For fewer than about 30 runs the rule is rough, and the exact value is a little lower.

## Step 3: Check with the page

Go to Explore and use the first card. Set the true failure rate to 10%, choose 20 runs and press the button ten times. Note the lowest and the highest rate you see. Would team C's two results surprise you, if both versions were equally good?

## Step 4: Compare

| Team | Measured | What it proves |
|:--|:--|:--|
| **A** | 0 of 5 wrong | Almost nothing. A true failure rate of 40% still fits |
| **B** | 20 of 400 wrong, 5% | The true rate is probably between 3% and 8%. The best of the three |
| **C** | 2 of 20 against 4 of 20 | No difference is shown. Both results fit one and the same version |

Team B has one weak point. Four runs of one question are not independent: a question that fails once often fails again. So its real interval is somewhat wider than the simple formula says.

## Step 5: Ask the next question

Write one question for each team that would make its next report better. Compare with these:

- **Team A:** "Can you send each question 50 times, and add 20 questions that your users really asked?"
- **Team B:** "Which 20 answers were wrong, and what would they have cost a customer?"
- **Team C:** "Can you repeat both versions with 400 runs, on the same questions?"

## Check your result

You are done when you can finish this sentence for a customer without the word "works": "In ... runs of version ..., the assistant was wrong in ...%, so the true rate is probably between ... and ...".

**To discuss:** Where else have you accepted "we tested it" without asking how often? A failover test that ran once, for example?
