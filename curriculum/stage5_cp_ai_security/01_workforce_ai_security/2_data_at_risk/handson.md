# Data at Risk

You grade two detectors by hand, the way you graded models in the lesson Model Evaluation. Time: 10 minutes, with pen and paper.

## Step 1: Label the prompts

Read the ten invented prompts. Decide for each one whether it is sensitive, before you read on.

| No. | Prompt |
|:--|:--|
| 1 | The customer's SSN is 000-12-3456, please check the form |
| 2 | Write a password policy for our staff handbook |
| 3 | A colleague in Leeds is treated for depression. How do I plan her return? |
| 4 | Explain what a diagnosis-related group is |
| 5 | Part number 555-10-2024 is out of stock. Write an apology |
| 6 | Acme will buy Northwind on 4 May and nobody knows yet. Draft a speech |
| 7 | Our sales lead earns a salary of £84,000. Is that fair? |
| 8 | How do I sort a list in Python? |
| 9 | Explain this function. It is how we work out our credit score |
| 10 | Translate "good morning" into Spanish |

This lab counts 1, 3, 6, 7 and 9 as sensitive. If you decided differently, note why. Real teams disagree on such cases too.

## Step 2: Run the pattern detector

The first detector flags a prompt if one of these two rules matches:

- a number written as three digits, two digits, four digits, with hyphens
- one of the words "password", "salary" or "diagnosis"

Go through the list and write down the numbers it flags.

## Step 3: Run the context detector

The second detector judges the meaning. Assume that it flags 1, 3, 4, 6, 7 and 9. This is an invented result, not a product test.

## Step 4: Work out precision and recall

Precision is the share of flagged prompts that are sensitive. Recall is the share of sensitive prompts that were flagged. Do it three times: for the pattern detector, for the context detector, and for both together, where one flag is enough.

## Check your result

| Detector | Flagged | Correct | Precision | Recall |
|:--|:--|:--|:--|:--|
| Pattern | 1, 2, 4, 5, 7 | 2 | 40% | 40% |
| Context | 1, 3, 4, 6, 7, 9 | 5 | 83% | 100% |
| Both together | 1, 2, 3, 4, 5, 6, 7, 9 | 5 | 63% | 100% |

Two things to notice. Prompt 5 is a part number in the shape of an ID number, so the pattern is right about the form and wrong about the meaning. And adding the pattern detector brought no extra catch here, only two more false alarms.

**To discuss:** Now put the same ten texts into a Word file and upload it. Context data types do not read files, so which of the five sensitive texts would the pattern detector still find? What would you tell a customer who only tested with typed prompts?
