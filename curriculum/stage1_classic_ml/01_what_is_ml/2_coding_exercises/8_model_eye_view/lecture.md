# Model's Eye View

Reading a digit from 64 bare numbers is hard work for you. A trained model gets 96% of unseen digits right in this form. It is not cleverer than you. It works in the only form it knows, while you had to give up the picture. This lecture uses that change of view to tie the lesson together.

## Your strength and the model's

You recognise a 7 because you have seen shapes all your life. In a row of numbers that experience does not help. The model has no such experience to lose. It has compared about 1,400 rows with their labels and found weights that turn 64 numbers into ten scores, one for each digit. The highest score wins.

That explains why it does not tire and why it takes a fraction of a second. It also explains its limits. The model cannot say "this is odd, look at the paper". It multiplies and adds.

## A connection looks the same as a digit

For a security model the row holds other measurements. The figure puts both next to each other. In the lower row a person sees a megabyte, port 443 and a high entropy. The model sees nine numbers.

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_security_parallel.png" alt="Two rows of numbers: the first ten pixels of a digit with the label 0, and nine features of a connection with the label malicious">
  <div class="vis-caption">Two subjects, one form: a row of numbers and a label. The connection is an invented example.</div>
</div>

The algorithm works the same way on both rows. What changes is the work before it, and there your knowledge counts:

| | Digits | Network connections |
|:--|:--|:--|
| Features | 64 pixels, all from 0 to 16 | Bytes, ports, flags, ratios on very different scales |
| Labels | Clear, a person can check them | Costly, sometimes disputed |
| Classes | About 180 of each | Attacks are rare |
| Change over time | None | New software, new attacks |

Only the last row is new. In this lesson you have looked at the shape of the data, the spread of the columns, the balance of the classes and the link between feature and label. Practitioners call this first look at the data **exploratory data analysis**. It comes before every model, whatever the subject.

## A model always answers

What does the model say if the row is nonsense? We fed 2,000 rows of random numbers to the trained digit model. It named a digit each time, and for half of the rows it claimed to be more than 97% sure.

The model has no box for "I do not know". Its confidence compares the ten digits with each other. It does not say whether the input is a digit at all. In a product, something outside the model has to check that the input makes sense.

## The numbers can be chosen by an attacker

Nobody draws a 7 to fool a digit model. In security the other side works against you, and it needs to change only the numbers, not the attack.

> **Security angle:** Encrypted malware often has a high entropy, so entropy is a popular feature. An attacker can add a few megabytes of plain text to the file. The malware does the same as before, but the average entropy falls and the row looks harmless. Good products therefore combine features that are hard to fake together, and add a sandbox that watches what the file does.

<!-- keeps the two boxes apart -->

> **Takeaway:** A model never sees a packet, a file or a user. It sees the numbers that somebody chose to measure, and it always gives an answer.
