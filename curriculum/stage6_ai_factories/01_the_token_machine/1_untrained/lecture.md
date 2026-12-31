# Untrained

A new machine has random knobs. Before anyone can improve it, one question needs a number: how wrong is it? The answer is a test over a whole text, and one figure that sums up the result. A security team does the same with a new detection rule before it trusts the alerts.

## A text becomes a quiz

Take the sentence "the cat sat on the mat". Cover everything after the first word and ask the machine for the next one. Then uncover one more word and ask again. The text supplies the right answers itself, so nobody has to label anything.

Six words give six quizzes. The last one asks for "stop", the sign that the text is over.

| The machine sees | Right word | Its score | Error |
|:--|:--|--:|--:|
| the | cat | 17% | 1.76 |
| the cat | sat | 29% | 1.25 |
| the cat sat | on | 24% | 1.44 |
| the cat sat on | the | 9.6% | 2.35 |
| the cat sat on the | mat | 9.9% | 2.31 |
| the cat sat on the mat | stop | 9.7% | 2.33 |

## The error looks only at the right word

The lesson "How LLMs Work" called this number the **loss**: the negative natural logarithm of the right word's score. A score of 100% gives an error of 0. A small score gives a large error.

The curve is steep where it matters. Going from 50% to 100% removes 0.69 of error. Going from 1% to 2% removes the same 0.69. In both cases the score has doubled. The error therefore punishes one confident miss harder than several near misses.

Which wrong word the machine preferred plays no part. Only the share that the right word received counts.

## Worse than knowing nothing

Averaged over the six quizzes, the error is **1.91**. Is that bad? Compare it with a machine that has no opinion and gives each of the six words the same 17%. Its error is 1.79, so the random machine does slightly worse than an even guess.

Random knobs do not mean "no opinion". They mean strong opinions without a reason: this machine puts "sat" on top whatever it sees. On the second quiz the answer happens to be "sat", so the count shows one right out of six.

That single hit says nothing about skill. The average error does, because every quiz counts in it and so does the confidence behind each answer. This average is the number that training works on.

> **Security angle:** The same trap waits in a product demo. If 10 of 1,000 connections are malicious, a detector that calls everything harmless is right 990 times and catches nothing. When a vendor shows you one impressive answer from a model, ask for the figures over many cases: how many attacks were caught, and how many alarms were false.

<!-- keeps the two boxes apart -->

> **Takeaway:** Judge a model by its average error over many questions, never by one answer that looks right.
