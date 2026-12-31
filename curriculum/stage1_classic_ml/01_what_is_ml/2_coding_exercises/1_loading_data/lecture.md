# Dataset Shape

A customer says: "We have two years of firewall logs, can you train something on them?" The first useful answer is a question about shape. How many rows, how many columns, and which column holds the right answer? This lecture shows how to read the shape of a dataset, and why the answer column needs care.

## Rows, columns and one special column

Nearly every dataset in this course is a table. One row is one sample, one column is one feature. The digits have 1,797 rows and 64 columns, written `(1797, 64)`, with the rows always first. The labels are kept apart, in a list of 1,797 answers.

By habit the table of features is called `X` and the list of labels `y`. Row 0 of `X` belongs to entry 0 of `y`, row 1 to entry 1, and so on. Counting starts at 0, so the last sample has the number 1796.

| Problem | Features (X) | Label (y) |
|:--|:--|:--|
| Digits | 64 pixel values | Digit 0 to 9 |
| Phishing | Length of the URL, number of dots, has an `@` | Phishing or not |
| Intrusion | Bytes sent, duration, SYN flags | Malicious or not |
| Malware family | File size, entropy, imported functions | Name of the family |

## One call, one bundle

The library scikit-learn brings a few small datasets along. `load_digits()` returns one of them as a **Bunch**, a container with named parts. The figure shows the four you will use. Notice that `.data` and `.images` hold the same pixels in two shapes.

<div class="lecture-visual">
  <img src="/static/lecture_assets/loading_bunch_structure.png" alt="load_digits() at the top with arrows to four boxes: .data with shape (1797, 64), .target with (1797,), .images with (1797, 8, 8) and .DESCR with a text">
  <div class="vis-caption">What <code>load_digits()</code> returns. The model gets <code>.data</code>, you plot <code>.images</code>, and <code>.target</code> holds the labels. <code>.DESCR</code> tells where the data comes from.</div>
</div>

Read `.DESCR` once for every dataset you did not make yourself. Here it reveals that all the digits come from only 13 people. Whether a model copes with the handwriting of a 14th person is a question this dataset cannot answer.

## Names make a table readable

`digits.data` has no column names, only positions. The library pandas puts the same numbers into a **DataFrame**, a table with names, and adds the label as a last column:

```python
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target
```

The part in square brackets is a short loop. It writes the 64 names `pixel_0` to `pixel_63`. After the second line, `df.shape` is `(1797, 65)`.

<div class="lecture-visual">
  <img src="/static/lecture_assets/loading_dataframe_preview.png" alt="The first six rows of the DataFrame with six of the pixel columns and the target column">
  <div class="vis-caption">The first six rows of the DataFrame. Only six of the 64 pixel columns are shown. The last column, <code>target</code>, is the label.</div>
</div>

Names also make questions short. `df[df["target"] == 3]` reads from the inside out: compare each label with 3, then keep the rows where that is true.

## The answer must not slip into the question

Look at the 65 again. Sixty-four columns are features, and one is the answer. If all 65 go into training, the model finds the shortcut and reads the label. We tried it: a decision tree scored 100% on unseen images, and it had learned nothing about handwriting. This fault is called **data leakage**. Drop the label column before training, and be suspicious of any perfect score.

## Four questions about a customer's logs

> **Security angle:** Leakage in logs is harder to see. A column named `analyst_verdict` or `quarantined_at` is filled only after somebody has decided. A model trained with it looks brilliant in the test and fails on live traffic, where the column is still empty. So ask four things: how many rows, how many columns, who set the label, and when was each column filled?

<!-- keeps the two boxes apart -->

> **Takeaway:** Before you talk about models, ask for the shape: rows, columns and a trustworthy label. Without the label there is nothing to learn from in this kind of machine learning.
