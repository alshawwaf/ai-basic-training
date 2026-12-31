# Spot the Difference

Which digits will a model mix up? You can answer that before you train one. Average all images of each digit, compare the averages, and look for pairs that differ in few places. In security the same comparison tells you which attack will hide in normal traffic.

## One typical image for each digit

No two people write a 3 in the same way. Lay all 183 images of a 3 on top of each other and average every pixel. The personal parts blur and the common shape remains. This average image is called a **prototype**.

```python
threes = digits.images[digits.target == 3]   # keep the images labelled 3
prototype = threes.mean(axis=0)              # average over the images: 8 x 8 values
```

The first line is a filter. `digits.target == 3` gives True or False for each image, and only the True ones stay. You will use this pattern in almost every lesson.

In the row below, look for pairs that put their ink in the same places. Strong ink marks the pixels that nearly every writer fills. Faint ink shows where people differ.

<div class="lecture-visual">
  <img src="/static/lecture_assets/average_digits_per_class.png" alt="Ten blurry images in a row, the average of all samples of each digit from 0 to 9">
  <div class="vis-caption">The prototypes of all ten digits, calculated from the 1,797 images. Compare 3 with 9, and 1 with 8.</div>
</div>

## How to measure "looks alike"

Subtract one prototype from the other, pixel by pixel, and ignore the sign. The average of the 64 results is one number: 0 means identical, 16 would mean opposite everywhere. A small number means that the model has few pixels to tell the two apart.

| Pair | Average difference | Place among 45 pairs |
|:--|--:|--:|
| 3 and 9 | 1.59 | 1, most alike |
| 1 and 8 | 1.70 | 2 |
| 8 and 9 | 1.77 | 3 |
| 1 and 7 | 2.66 | 17 |
| 3 and 4 | 3.97 | 45, least alike |

The pair 1 and 7 is the surprise. People confuse them, yet here they are only 17th. We compare shapes, the model compares pixels, and in this dataset the strokes of a 1 and a 7 fall on different cells.

## Does it predict real mistakes?

Mostly. We trained a model 20 times on different parts of the data and counted 267 mistakes on unseen images. The 15 pairs that look most alike produced 169 of them, the 15 least alike only 23. The pair 1 and 8 led with 39 mistakes.

It is a tendency, not a law. The pair 5 and 9 came second with 25 mistakes, although it is only 12th in the ranking. An average hides the spread: some people write a 5 that comes close to a 9, and the prototype does not show them.

That is why you also look at single samples before training. A few minutes of looking finds what no average shows:

- **Wrong labels:** a 7 filed as a 1, a harmless file marked as malware
- **Broken records:** rows that hold only zeros because a sensor was down
- **Shortcuts:** all attacks come from one sensor, so the model learns the sensor
- **Poisoned data:** samples that an attacker placed in the training set

## The pair that matters to a defender

> **Security angle:** Malware that calls home over HTTPS, known as C2 beaconing, uses port 443 and small encrypted requests. So does a software update check. In bytes and ports the two prototypes nearly overlap, like 3 and 9. A model then has two ways to fail: missed attacks or false alarms. The cure is a feature on which they differ, such as how regular the time between requests is.

<!-- keeps the two boxes apart -->

> **Takeaway:** Models see differences, not images. Where two classes hardly differ in the features you collect, a better algorithm helps less than a better feature.
