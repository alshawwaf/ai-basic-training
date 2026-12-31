# What is Machine Learning?

Before anyone trains a model, they look at the data. This first lesson does that with 1,797 small images of handwritten digits. You learn what features and labels are, which columns carry no signal, and how a detector can be 95% accurate and still catch nothing.

You need no experience with machine learning. The labs use a little Python, and every line is given and explained.

## The nine steps

Each step has a page to explore on the training site and a lecture. Eight of them also have a lab with a solution.

| Step | What you learn | Texts |
|:--|:--|:--|
| What is Machine Learning? | Rules against examples, and the words sample, feature, label and model | [Lecture](2_coding_exercises/0_what_is_ml/lecture.md) |
| Pixels Are Numbers | How an image becomes a row of 64 numbers | [Lecture](2_coding_exercises/5_what_model_sees/lecture.md), [lab](2_coding_exercises/5_what_model_sees/handson.md) |
| Spot the Difference | Which digits a model will mix up, and how to see it before training | [Lecture](2_coding_exercises/4_visualise/lecture.md), [lab](2_coding_exercises/4_visualise/handson.md) |
| Dataset Shape | Rows, columns, labels, and the label that slips into the features | [Lecture](2_coding_exercises/1_loading_data/lecture.md), [lab](2_coding_exercises/1_loading_data/handson.md) |
| Useless Pixels | Standard deviation, missing values, and what to drop | [Lecture](2_coding_exercises/2_statistics/lecture.md), [lab](2_coding_exercises/2_statistics/handson.md) |
| Class Balance | Why rare attacks are hard to learn and hard to test | [Lecture](2_coding_exercises/3_class_balance/lecture.md), [lab](2_coding_exercises/3_class_balance/handson.md) |
| Accuracy Trap | Why accuracy misleads, and what recall and precision add | [Lecture](2_coding_exercises/6_accuracy_trap/lecture.md), [lab](2_coding_exercises/6_accuracy_trap/handson.md) |
| Pixel Importance | Correlation as a first filter, and where it goes blind | [Lecture](2_coding_exercises/7_pixel_importance/lecture.md), [lab](2_coding_exercises/7_pixel_importance/handson.md) |
| Model's Eye View | What a model receives, and what it cannot know | [Lecture](2_coding_exercises/8_model_eye_view/lecture.md), [lab](2_coding_exercises/8_model_eye_view/handson.md) |

## The five solutions

The labs lead to five scripts. Two of them grow over several steps.

| Script | Built in |
|:--|:--|
| [solution_what_model_sees.py](2_coding_exercises/5_what_model_sees/solution_what_model_sees.py) | Pixels Are Numbers, Pixel Importance, Model's Eye View |
| [solution_visualise.py](2_coding_exercises/4_visualise/solution_visualise.py) | Spot the Difference |
| [solution_loading_data.py](2_coding_exercises/1_loading_data/solution_loading_data.py) | Dataset Shape |
| [solution_statistics.py](2_coding_exercises/2_statistics/solution_statistics.py) | Useless Pixels |
| [solution_class_balance.py](2_coding_exercises/3_class_balance/solution_class_balance.py) | Class Balance, Accuracy Trap |

Run a script from the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage1_classic_ml/01_what_is_ml/2_coding_exercises/1_loading_data/solution_loading_data.py
```

## The same ideas as small programs

Nine scripts with sliders and prompts, and one notebook, let you try the ideas on your own computer.

- [Explore First, Read Later](1_interactive_intro/EXPLORE_README.md): the ten explorations and how to run them
- [Challenge Cards](1_interactive_intro/challenge_cards.md): questions with hidden answers for each exploration
- [Interactive introduction](1_interactive_intro/README.md): how to start the training site

The next lesson is [Linear Regression](../02_linear_regression/README.md). All lessons of the stage are listed in [Stage 1: Classic ML](../README.md).
