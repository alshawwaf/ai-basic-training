# Lesson 1.1 — Challenge Cards

After you have played with each `explore_*.py`, come back here and try the challenges. Think each one through first, then click the bar under the question to open its answer.

---

## Step 0 — First Look

**Q1.** You ran the script 10 times. How many digits were *immediately* obvious to you? How many made you hesitate?

> **Answer:** If even *you* hesitate on some digits, a model will too. The hard samples are why we measure accuracy on a test set instead of trusting the training score. A LogisticRegression trained on 80% of these digits scores 100% on its training data and about 96% on the rest. The missing 4% are the hard samples, and only the test set shows them.

---

## Step 1 — Draw a Digit

**Q1.** You set every pixel to either 0 or 16 (no shades of grey). Did your digit still look like a digit?

> **Answer:** Probably yes, but blockier. The shades of grey come from how the images were shrunk to 8x8. If you **threshold** the pixels to 0/1 (brightness 8 or more becomes 1), a LogisticRegression still gets about 93% right, against about 96% with the grey values. Most of the signal is in *where* the ink is. The shades add a few points.

**Q2.** You replaced `MY_DIGIT` with random noise. Could the model still classify it?

> **Answer:** It will produce *some* prediction — the model always returns one of the 10 classes. The prediction is meaningless, but the model does not know that. A LogisticRegression trained on the digits gives random noise a typical confidence well above 90%. This is why you'll later learn about **calibration** and **uncertainty**: a model that says "I don't know" is more useful than one that confidently picks a random label.

---

## Step 2 — Spot the Difference

**Q1.** Which digit pair has the *least* difference?

> **Answer:** It depends on which samples you drew. Averaged over all samples, **(3, 9)** has the smallest total difference (211), followed by **(1, 8)** and **(3, 8)** (225 each). A 3 and a 9 share the top curve and the right side. The pair (1, 7) looks similar to you, but its average difference is 256, because the strokes sit on different pixels. A model compares pixels, not shapes.

**Q2.** You picked (1, 7) and clicked "New pair" five times. Did the difference map stay similar or change a lot?

> **Answer:** The difference map *moves around*. That's because the digit 1 is drawn in many different positions and slants — sometimes leaning left, sometimes centred. This **within-class variation** is what makes classification hard. A naive "compare to one example" approach would fail; the model has to learn what's *consistently* true across all 1s.

---

## Step 3 — Dataset Shape (Jupyter)

**Q1.** What's the average brightness of all 8s vs all 1s? Why?

> **Answer:** 8s are only slightly brighter: 5.16 per pixel against 4.89 for 1s. That is less of a gap than most people expect. The 1s in this dataset are drawn with a thick stroke, so they hold almost as much ink as an 8. Take a random 8 and a random 1, and the 8 is brighter only about 63% of the time. **Total brightness** is a weak feature. *Where* the ink sits matters much more.

---

## Step 4 — Useless Pixels

**Q1.** At threshold 0, how many pixels are "useless"?

> **Answer:**
>
> **3 pixels** are exactly zero across the whole dataset: `pixel_0` in the top left corner, `pixel_32` on the left edge and `pixel_39` on the right edge. Push the slider to 5 and 19 pixels are dropped. Push it to 10 and 21 are dropped, which leaves 43. A LogisticRegression on those 43 pixels is as accurate as on all 64. At 20 only 29 pixels are left and accuracy falls by about 2 points. That is less than half of the features for a small cost.

**Q2.** The dropped pixels concentrate where? Why?

> **Answer:** The left and right edges of the 8x8 image, corners included. Almost no digit reaches the side edges. The top and bottom rows stay useful in the middle columns, because most strokes touch them. Those edge pixels are near zero in almost every sample, so their variance is low, and they add almost nothing to what the other pixels already tell.

---

## Step 5 — Class Balance

**Q1.** You shrunk class 0 to 10 samples. What's the new imbalance ratio?

> **Answer:** The other classes have ~180 samples each, so the ratio jumps to ~18:1. That doesn't sound catastrophic, but in security workloads you're often looking at 1000:1 or worse. The principle scales: as the rare class shrinks, accuracy stops being meaningful.

**Q2.** Does the *worst* class matter, or only the *rarest*?

> **Answer:** Both — but for different reasons. The *rarest* class drives the imbalance ratio and breaks the accuracy metric. The *hardest* class (the one whose prototype overlaps with others) drives the model's mistakes. They're often not the same class. You need to look at **per-class recall** to see which is which.

---

## Step 6 — Accuracy Trap

**Q1.** At 5 attack samples, what's the accuracy? What's the recall?

> **Answer:** Accuracy is about **99.6%**, higher than the roughly 97% you get with all 180 attack samples. Recall on the attack class usually drops to **0%**. The test part holds only 2 attacks, so a lucky draw can also show 50% or 100%: in about three of four random draws the model caught none. It has learned the lazy strategy: predict "normal" for nearly everything. Accuracy rewards it, and it catches **almost no** attacks. This is the most important takeaway of Lesson 1.1.

**Q2.** Why is the model making this choice?

> **Answer:** LogisticRegression's loss adds up the error of every sample, and each sample weighs the same, whatever its **class**. With 1617 normal samples and 5 attack samples, predicting "normal" for everything misclassifies 5 samples; predicting "attack" for everything misclassifies 1617. The math favours the lazy strategy. The fix is **class weights**, **resampling**, or **a metric that punishes the lazy strategy** (recall, F1). Lesson 1.5 covers the metrics, and class weights come back in Stage 3.

---

## Step 7 — Average Digits

**Q1.** Which digit pair has the smallest distance between prototypes?

> **Answer:**
>
> **(1, 8)** with a distance of 20.95, just ahead of **(3, 9)** with 21.10. These pairs put most of their ink in the same places. The pair (4, 9), which many people expect here, is far down the list with 38.69. A nearest-prototype classifier often mixes up 1 and 8. A trained classifier makes that mistake less often, because it learns which pixels really separate the two classes.

**Q2.** Which pair has the largest?

> **Answer:**
>
> **(6, 7)** with 43.51, almost level with **(3, 4)** with 43.50. A 6 has its ink at the bottom and left, a 7 at the top and right. A 3 leaves the left side empty, where a 4 has its first stroke. Pairs this far apart are almost never confused.

---

## Step 8 — Pixel Importance

**Q1.** Where do the most predictive pixels sit?

> **Answer:** In the **middle columns**. The strongest single pixel, `pixel_52` (0.39), sits low: row 6, column 4. The next four (0.23 to 0.28) are `pixel_27`, `pixel_35` and `pixel_28` in the **centre** and `pixel_12` near the **top**. The left edge scores close to 0 because it is almost always empty. The right edge is low too, except `pixel_63` in the bottom right corner (0.18). Even 0.39 is only a moderate link, so no pixel does the job alone.

**Q2.** High-variance != high-correlation. Why?

> **Answer:** Variance ignores the label. Correlation asks whether the value rises or falls in a straight line with the label. `pixel_43` has the second highest variance of all 64 pixels, but its correlation is 0.01. That does **not** make it useless: it is bright for a 4 (12.4 on average) and dark for a 9 (0.6). Its value just goes up and down as you move from 0 to 9. **Variance tells you a feature could carry information. Correlation finds only the straight-line part of it.** For a label that is a category, treat a low correlation as a hint, not a verdict.

---

## Step 9 — Model's Eye View

**Q1.** You played 5 rounds. How did you score? How did the model do on the same task?

> **Answer:** A trained LogisticRegression gets about 96% on digits it has not seen. You probably got something between 1/5 and 3/5. The model isn't smarter than you — it has seen more than a thousand training examples and learned to spot statistical patterns across all 64 numbers at once. Your brain is doing image recognition; the model is doing **arithmetic on a feature vector**. That arithmetic generalises to network logs, sensor readings, and medical records — anywhere you can encode the input as a list of numbers.

---

## After all 10 challenges

If you've answered most of these without peeking, you understand the core ideas of Lesson 1.1: **what data is, why class balance matters, why accuracy lies, how features carry signal, and what the model actually sees.**

You're ready for Lesson 1.2.

---

## Where next

- **The explorations:** [Explore First, Read Later](EXPLORE_README.md)
- **The written lectures and labs:** [What is Machine Learning?](../README.md)
- **Next lesson:** [Lesson 1.2: Linear Regression](../../02_linear_regression/README.md)
