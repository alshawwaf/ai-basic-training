# What is Machine Learning?

A phishing filter built on fixed rules catches the mails its author thought of. The next campaign uses other words and walks past it. Machine learning turns the work around: you collect mails that people have already sorted, and a program works out the rules from them.

## Rules you write, rules a program finds

Think of a rule such as "block the mail if it says *urgent* and holds a link". You wrote it, you can read it, and you must change it when the attackers change. A learned filter starts from thousands of sorted mails instead. It finds which features separate the two piles, also ones you would never have checked.

| | You write the rules | The program finds the rules |
|:--|:--|:--|
| You provide | Rules | Examples with the right answer |
| You get | A decision for each input | A model that decides for each input |
| When the world changes | Edit the rules | Collect new examples and train again |
| When it goes wrong | Read the rule | Look at the data it learned from |

Neither side replaces the other. A blocklist is the better tool for a file hash you know is bad. A model earns its place where the pattern is too large or too fuzzy to write down.

## The words you need for the rest of the course

Every example in this stage has the same parts. This lesson uses 1,797 small images of handwritten digits, because you can check the answer with your own eyes. The security column shows that nothing but the subject changes.

| Word | Here | In a security product |
|:--|:--|:--|
| Sample | One image | One connection, mail or file |
| Feature | The darkness of one pixel | Bytes sent, port, entropy |
| Label | The digit a person wrote, 0 to 9 | Benign or malicious |
| Model | Numbers that turn pixels into a digit | Numbers that turn features into a verdict |

The picture shows one sample from both sides. On the left are its 64 features, on the right the image you recognise. Its label is 0.

<div class="lecture-visual">
  <img src="/static/lecture_assets/loading_digit_sample.png" alt="An 8 by 8 grid of numbers from 0 to 15 on the left, and the same grid drawn as a handwritten 0 on the right">
  <div class="vis-caption">The first image of the dataset, as numbers and as a picture. A high number means a lot of ink. The hollow middle of the 0 is a block of zeros.</div>
</div>

## What training leaves behind

An **algorithm** is the method that looks for the pattern. A **model** is what the method leaves behind: a set of tuned numbers. The algorithm is the recipe, the model is the cake. For the digits, a common algorithm called logistic regression ends with 650 numbers: ten digits, each with 64 weights and one starting value.

Training happens once and takes the effort. After that you keep the numbers and use them on data the model has never met. That second part is what counts. In our tests this small model named every training image correctly, and 96% of the images it had not seen.

## What a model cannot know

A model knows the examples it was given and nothing else. Show the digit model a letter A and it still answers with a digit, because digits are all it has. If the examples are old, one-sided or wrongly sorted, the model learns that too, and no algorithm repairs it. This is why the lesson looks at data before it trains anything.

## The same idea in a security product

> **Security angle:** A signature asks "have I seen this exact thing?" A model asks "does this look like the things I was shown?" The second question can catch a new malware variant with a new hash. It can also be wrong. So ask of any product with a model inside: which data was it trained on, how old is that data, and who decided what counts as malicious?

<!-- keeps the two boxes apart -->

> **Takeaway:** Machine learning finds the rules in examples instead of in someone's head. The model can only be as good as the examples and the labels behind it.
