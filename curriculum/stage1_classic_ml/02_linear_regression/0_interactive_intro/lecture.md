# What Is a Model?

A vendor says: "We shipped a new model last night." What exactly did they ship? A file with numbers in it. A model is a set of numbers that turns an input into an output, and the model of this lesson has only two of them.

## Two numbers describe the whole server

You have 500 measurements of a web server: requests per second, and the response time in milliseconds. A straight line through that cloud needs two numbers.

- The **weight** says how steep the line is. Here it is about 1.82: each extra request per second adds 1.82 ms.
- The **bias** says where the line starts. Here it is about 28: the response time the line gives for a server without traffic.

With these two numbers you can predict any response time in the measured range:

```python
response_time = weight * requests_per_second + bias
```

That line is the whole model. The 500 measurements are not part of it. You could delete them after training and the model would still answer, because everything it learned sits in the weight and the bias.

## The algorithm finds the numbers, the model keeps them

People use the words *algorithm* and *model* as if they meant the same. They are two different things, and customers' questions become much easier once you keep them apart.

| | Algorithm | Model |
|:--|:--|:--|
| What it is | A procedure | The numbers it found |
| When it works | During training | At every prediction |
| In this lesson | "Find the line with the smallest error" | weight 1.82, bias 28.07 |
| Who has it | Everyone: it is in every textbook | Whoever trained it |

The algorithm needs a way to compare two lines, so it needs a score. This lesson uses **RMSE** (root mean squared error): the typical distance between the line and the real measurements, in milliseconds. A weight of 0.5 and a bias of 120 give an RMSE of 89 ms. The best line on these 500 rows gives 15.1 ms. The picture shows both on the same data.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_two_lines.png" alt="The 500 measurements with two lines. The dashed line with weight 0.50 and bias 120 is too flat and has an RMSE of 89.2 ms. The solid line with weight 1.82 and bias 28 follows the cloud and has an RMSE of 15.1 ms.">
  <div class="vis-caption">Same data, two pairs of numbers. The dashed line is far too flat and misses most points. The solid line runs through the middle of the cloud.</div>
</div>

No line can go lower. The measurements contain random noise of about 15 ms, and a straight line cannot follow noise. When you set the two numbers by hand you can come close to 15.1, but you cannot beat it. For a straight line the algorithm does not even have to search: a formula gives the best pair directly.

## The same idea with 175 billion numbers

Larger models hold more numbers and combine them in more elaborate ways. The principle does not change: training chooses the numbers, and the numbers are the product. Each one is called a **parameter**.

| Model | Parameters |
|:--|--:|
| Linear regression, this lesson | 2 |
| The digit classifier of the first lesson | 650 |
| ResNet-50, which recognises images | about 25.6 million |
| GPT-3, a language model of 2020 | 175 billion |

More parameters let a model describe more complicated patterns. They also make it harder to explain. You can read a weight of 1.82 aloud and discuss it. Nobody can do that with 175 billion numbers, and this is why simple models remain popular wherever a decision must be justified.

> **Security angle:** If a model is a file, it needs the protection of a file. Someone can copy it and own the result of your training. Someone can change a few numbers so that one kind of attack is no longer noticed. The file format matters too: scikit-learn models are often stored with Python's pickle format, and loading a pickle file can run any code hidden in it. Treat a model from an unknown source like an unknown executable. Ask a customer where their models come from, who can change them, and whether anyone checks a hash or a signature before loading.

<!-- keeps the two boxes apart -->

> **Takeaway:** A model is the set of numbers that training found. The algorithm is public; the numbers are the asset to protect.
