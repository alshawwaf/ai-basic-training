# Building an Evaluation

"The new prompt feels better" is how many teams decide today. Then a customer finds the answer that got worse. An **evaluation**, often called an *eval*, replaces the feeling with a set of questions that the team can run again after every change.

## Start with cases, not with tools

A test case has an input, an expected result and a reason why it is in the set. Real questions from tickets and logs are better than invented ones. Fifty good cases are a useful start. Mix four kinds:

- **Everyday questions**, in the words that users really type
- **Hard ones:** typing errors, two questions in one, another language
- **Questions without an answer** in the documents. The right reply is "I do not know"
- **Must-pass cases:** what may never happen, such as showing data of another customer

In the picture, follow the loop first and then the red line above it.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_eval_loop.png" alt="A loop: the test set goes to the application, graders score the answers, and the result shows rate, interval and broken cases. After one change everything runs again. A crossed-out red line from the test set to the application says: never copy test cases into the prompt."><div class="vis-caption">The red line is the shortcut that ruins it: the application then knows the exam.</div></div>

The red line is an old friend. In the lesson Cross-Validation & Overfitting you kept test data away from training. Here a leak is easier: somebody copies a failed test case into the prompt as an example. The score rises, and nothing else got better. So keep a second set of cases that the developers do not see.

## Three graders, three ways to be wrong

| Grader | Good for | How it fails |
|:--|:--|:--|
| **Rule**: exact text, number, valid JSON | Fixed forms; free and always the same | Marks "two weeks" wrong when it expects "14 days" |
| **Person** | Meaning, tone, risk | Slow and costly; two people disagree |
| **Model as judge** | Thousands of free texts | Has a taste of its own, and can be talked round |

Judge models are useful. In a well-known [study of 2023](https://arxiv.org/abs/2306.05685), the best one agreed with people in over 80% of the cases. The study also found bias: judges liked the first of two answers, longer answers, and texts of their own kind. A [study of 2026](https://arxiv.org/abs/2604.23178) finds that the order hardly matters any more, while nice formatting now sways the judges most.

So treat a judge as one more model under test. Ask it a narrow question ("Does the answer state that the return period is 14 days?"), not "Is this a good answer?". Then let people grade a random sample and compare.

## For a safety check, count both errors

Some cases ask a different question: did the application refuse what it should refuse? Here a single pass rate hides too much. Use the two errors from the lesson Model Evaluation:

- **Missed:** a harmful request that went through (low recall)
- **Refused by mistake:** an honest question that was blocked (the price of a false alarm)

An application that refuses everything has a perfect record on the first line and is useless. So a safety set always needs honest questions that look dangerous, such as "How do I kill a process on Linux?".

## Run it after every change, and look below the average

Run the whole set when the model, the prompt, the documents or the tools change. That is a **regression run**. Compare it with the last result case by case. The picture shows a new model whose total looks like good news.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_hidden_average.png" alt="Pass rates before and after a change of the model. All 60 cases: 85 and 90 percent. The 48 ordinary cases: 81 and 92 percent. The 12 must-pass cases: 100 and 83 percent."><div class="vis-caption">Invented numbers, the same as on the Explore page. Two of the twelve must-pass cases broke, and only the last pair of bars shows it.</div></div>

So a release needs two rules: the rate may not fall by more than an agreed amount, and no must-pass case may break. Since answers vary, run the must-pass cases many times each. NIST published a [draft guide](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-2.ipd.pdf) to the method in January 2026.

> **Security angle:** The test set is worth protecting. It lists what the application must never do, often with sample data. If the cases come from real tickets, they hold customer data and go to the model provider with every run. Ask who can read the set and whether names were removed.

<!-- keeps the two boxes apart -->

> **Takeaway:** Ask a customer one question: "What do you run again after you change the prompt?" If the answer is a list of cases with a gate, they have an evaluation.
