# Explore First, Read Later

These ten small programs belong to the lesson What is Machine Learning? Each one gives you a slider, a button or a prompt. Play with it until something surprises you, then move on. The lectures explain afterwards what you saw.

---

## How to run

Start in the main folder of the project, the one that holds `curriculum` and `portal`.

```bash
cd curriculum/stage1_classic_ml/01_what_is_ml/1_interactive_intro
python explore_00_first_look.py
```

Use a **normal terminal**, not a script runner inside an editor, so that matplotlib can open a window. The scripts need pandas, scikit-learn and matplotlib. If they are not installed yet, do part 1 of the lab [Pixels Are Numbers](../2_coding_exercises/5_what_model_sees/handson.md) first. The Jupyter step opens in JupyterLab (`pip install jupyterlab`) or VS Code:

```bash
jupyter lab explore_03_dataset_shape.ipynb
```

### On the training site

The same lesson also runs as a website on your own computer. Start in the main folder of the project again:

```bash
cd portal
pip install -r requirements.txt
python app.py
```

Open **[localhost:5000](http://localhost:5000)** and click the first lesson, **What is Machine Learning?**

---

## The 10 explorations

|   # | File                             | What you'll discover                                                                                    |   Time |
|----:|:---------------------------------|:--------------------------------------------------------------------------------------------------------|-------:|
|   0 | [explore_00_first_look.py](explore_00_first_look.py) | A random digit pops up. Can you read it? Some are easy, some are not. |  3 min |
|   1 | [explore_01_draw_digit.py](explore_01_draw_digit.py) | Edit an 8x8 grid of numbers in the source file, save, re-run. Pixels are just numbers.                  | 10 min |
|   2 | [explore_02_spot_difference.py](explore_02_spot_difference.py) | Pick any two digits. The "difference map" hints at the pixels a classifier relies on.                   | 10 min |
|   3 | [explore_03_dataset_shape.ipynb](explore_03_dataset_shape.ipynb) | Poke the `digits` Bunch object in Jupyter — `data`, `target`, `images`, `DataFrame`.                    | 10 min |
|   4 | [explore_04_useless_pixels.py](explore_04_useless_pixels.py) | A slider drops low-variance pixels. Watch the side edges disappear first.                                 | 12 min |
|   5 | [explore_05_class_balance.py](explore_05_class_balance.py) | Drag down the count of any class. Imbalance ratio explodes.                                             | 12 min |
|   6 | [explore_06_accuracy_trap.py](explore_06_accuracy_trap.py) | A real LogisticRegression retrains every slider tick. **Accuracy stays high while recall collapses.**   | 12 min |
|   7 | [explore_07_average_digits.py](explore_07_average_digits.py) | Average all 1s, all 7s, etc. Compare any pair, then rank every pair by confusability.                   | 12 min |
|   8 | [explore_08_pixel_importance.py](explore_08_pixel_importance.py) | A correlation slider highlights the pixels that rise or fall with the label. The rest still help a model. | 12 min |
|   9 | [explore_09_model_eye_view.py](explore_09_model_eye_view.py) | A guessing game. You see 64 raw numbers — no image. You'll feel why models need lots of data.           | 10 min |

The ten take about 100 minutes together. Programs 0 to 3 build the foundation, and 4 to 9 can be run in any order. On the training site, programs 2 and 7 share one page, Spot the Difference.

---

## Once you've finished

Open the [challenge cards](challenge_cards.md) for the "what happens if...?" prompts. Each one has a hidden spoiler with the answer.

The [lesson overview](../README.md) lists the lectures and labs that explain the same ideas.

---

## What you'll be able to answer after this track

- Why is "1797 samples, 64 features" the same shape as a network log?
- Why does a model care about *which* pixels differ, and not about the image?
- Why can you drop a third of the pixels without losing accuracy?
- Why does class imbalance break accuracy as a metric, and what should you use instead?
- What does a model receive when you hand it an image?

If you can answer these without looking back, you are ready for [Linear Regression](../../02_linear_regression/README.md).
