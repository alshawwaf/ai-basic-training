# HuggingFace Pre-trained Models

Trained models are one function call away. Use them to sort alerts, pull names out of reports and search by meaning, with no training data. They were not trained on your logs, so this lesson also shows you how to check them.

**Before this lesson:** [Lesson 4.1: How LLMs work](../01_how_llms_work/README.md)

---

## Concept: Use what already exists

Training a transformer from scratch is expensive. The BERT model of Google took four days on 4 to 16 Cloud TPUs ([BERT README](https://github.com/google-research/bert)). You don't need to do that.

The Hugging Face Hub hosts more than 3 million models ([Hub documentation](https://huggingface.co/docs/hub/index)). You can load one and use it in a few lines of code, or fine-tune it on your own labelled data.

---

## The pipeline API

The simplest way to use a pre-trained model. Say you have a string of text — a log line, a threat report excerpt, anything — and you want to run it through a classifier without training anything. Three lines:

```python
from transformers import pipeline

# Load a sentiment classifier
classifier = pipeline("text-classification", model="distilbert-base-uncased-finetuned-sst-2-english")
result = classifier("This threat intelligence report is alarming.")

# [{'label': 'NEGATIVE', 'score': 0.9942}]  (score rounded)
```

HuggingFace handles tokenisation, model loading, and post-processing automatically.

Always look up what a model was trained on. This one learned from [sentences in film reviews](https://huggingface.co/datasets/stanfordnlp/sst2), so it scores the tone of a text and not the threat. It calls "The attacker successfully gained domain admin rights." `POSITIVE` with 0.8960, and "We blocked every phishing email this week." `NEGATIVE` with 0.9985.

---

## Tasks available out-of-the-box

| Task                     | Pipeline name                       | Security use                                                          |
|:-------------------------|:------------------------------------|:----------------------------------------------------------------------|
| Text classification      | `text-classification`               | Sort emails or alerts, with a model that was trained for that job     |
| Named entity recognition | `ner`                               | Find names of people, organisations and places in reports             |
| Summarisation            | `text-generation` with a chat model | Summarise threat intel reports                                        |
| Question answering       | `text-generation` with a chat model | Answer questions about policy documents                               |
| Zero-shot classification | `zero-shot-classification`          | Sort text into your own categories without training, then check it    |

Older tutorials use the pipelines `summarization` and `question-answering`. Version 5 of `transformers` removed both and points to `text-generation` with a chat model instead ([migration guide](https://github.com/huggingface/transformers/blob/main/MIGRATION_GUIDE_V5.md#pipelines)). A chat model is a model that follows written instructions, like the ones in [Lesson 4.3](../03_llm_api/README.md).

---

## Zero-shot classification

Sort text into categories that you make up yourself, with no training data. Say you have the text of a SIEM alert and want to know which MITRE ATT&CK tactic it is about. You write the categories in the call, and the model ranks them:

```python
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

result = classifier(
    "Lateral movement detected: SMB connections to 15 internal hosts from workstation",
    candidate_labels=["lateral movement", "data exfiltration", "persistence", "normal traffic"]
)

# Labels sorted by confidence:
# lateral movement 0.9875, persistence 0.0080, data exfiltration 0.0040, normal traffic 0.0006
```

The model is so sure because the alert itself says "Lateral movement detected". Take these words away and leave only "SMB connections to 15 internal hosts from workstation", and the score drops to 0.6655. Give it "4 GB uploaded to an external file sharing site at 02:40", and it answers lateral movement again, which is wrong. Zero-shot reads words. It does not know what an event means. Exercise 1 shows you how to check it.

---

## Named Entity Recognition (NER) for threat intel

NER finds names in running text. Say you have a paragraph of threat intel text and you want to pull out who and what it is about:

```python
ner = pipeline("ner", aggregation_strategy="simple")
result = ner("The Lazarus Group used 192.168.1.1 and CVE-2021-44228 in the attack.")

# Finds one entity: ORG, Lazarus Group, score 0.9993
```

It finds the group, but not the IP address and not the CVE number. The call names no model, so the pipeline loads its default, [dbmdz/bert-large-cased-finetuned-conll03-english](https://huggingface.co/dbmdz/bert-large-cased-finetuned-conll03-english) (1.33 GB). That model knows four types only: persons, locations, organisations and miscellaneous names ([dataset card](https://huggingface.co/datasets/eriktks/conll2003)). Malware is not one of them. In eight test sentences it tagged the malware names Emotet and Ryuk as an organisation, a person or a miscellaneous name, depending on the sentence.

IP addresses and CVE numbers have a fixed pattern. A regex finds them, and you need no model for that:

```python
import re

text = "The Lazarus Group used 192.168.1.1 and CVE-2021-44228 in the attack."
print(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text))  # ['192.168.1.1']
print(re.findall(r"CVE-\d{4}-\d{4,}", text))             # ['CVE-2021-44228']
```

---

## What to notice when you run it

1. How fast it is to use a trained model: seconds for one log line, on a CPU
2. The score on each prediction, and that a wrong answer can have a high score
3. Which security log lines zero-shot gets right and which it gets wrong
4. What NER finds in a threat report sentence, and what it leaves out

---

## Workshop

You will use HuggingFace's `transformers` and `sentence-transformers` libraries to apply pre-trained models without training anything from scratch. Starting with zero-shot classification on security logs, you progress to semantic similarity search, which is the search step of the RAG system in Lesson 4.4.

Work through the exercises in order, because each one builds on the previous.

### Exercises

| # | Lecture                                                           | Lab                                          | Solution                                                                  | What you do                                           |
|:--|:------------------------------------------------------------------|:---------------------------------------------|:--------------------------------------------------------------------------|:------------------------------------------------------|
| 1 | [Zero-shot classification](1_zero_shot_classification/lecture.md) | [Lab](1_zero_shot_classification/handson.md) | [Script](1_zero_shot_classification/solution_zero_shot_classification.py) | Classify security logs with no training, and check it |
| 2 | [Sentence embeddings](2_sentence_embeddings/lecture.md)           | [Lab](2_sentence_embeddings/handson.md)      | [Script](2_sentence_embeddings/solution_sentence_embeddings.py)           | Encode sentences as vectors and compare their meaning |
| 3 | [Semantic search](3_semantic_search/lecture.md)                   | [Lab](3_semantic_search/handson.md)          | [Script](3_semantic_search/solution_semantic_search.py)                   | Build a search engine over a security knowledge base  |

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Setup

```bash
pip install transformers sentence-transformers torch
```

### Run an exercise

```bash
# from the main folder of the project, the one that holds "curriculum"
python curriculum/stage4_genai/02_huggingface/1_zero_shot_classification/solution_zero_shot_classification.py
```

### Tips

- The first run downloads the model: 1.63 GB for exercise 1, and 91 MB that exercises 2 and 3 share. Later runs use the local cache.
- If the internet is slow, use a lighter model for exercise 1: `valhalla/distilbart-mnli-12-1`, 890 MB. Its scores differ from the ones in the lab.
- All exercises work on a CPU, with no GPU required.

**Next lesson**

- [Lesson 4.3: Working with LLM APIs](../03_llm_api/README.md), to move from fixed pipelines to a model you direct in plain language
- Back to [Stage 4](../README.md)
