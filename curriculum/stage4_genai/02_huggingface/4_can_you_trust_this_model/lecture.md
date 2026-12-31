# Can You Trust This Model?

In the last three steps you loaded models that strangers trained. Would you install a program from a stranger in the same way? A model file is software from the internet, so it deserves the questions you ask about any download: who made it, what can it do, and is it still the same file?

## Loading a file can run code

Many older model files are **pickle** files, the usual way in which Python saves objects. A pickle is not a table of numbers. It is a list of instructions that Python follows while it loads, and one of them can be "call this function". Whoever wrote the file chooses the function.

The format **safetensors** was made to end this. A file holds a length, a table in JSON and the numbers. The picture compares the two:

<div class="lecture-visual">
  <img src="/static/lecture_assets/mt_two_formats.png" alt="Top row, pickle: fetch a function, take this text, call it, take these numbers. Loading runs code. Bottom row, safetensors: 8 bytes with the length, 64 bytes with name, type, shape and position as JSON, 12 bytes with three numbers. Loading reads data.">
  <div class="vis-caption">Above, instructions that a computer follows. Below, the 84 bytes of the file you write in the lab: a table and three numbers, and no place for a function.</div>
</div>

A safe format does not make a repository safe. Some models bring their own Python files, and the setting `trust_remote_code=True` runs them on your computer. Leave it off until somebody has read that code.

## The scan helps, and it misses things

The Hugging Face Hub checks files with [an antivirus scanner](https://huggingface.co/docs/hub/security-malware) and lists [the functions a pickle asks for](https://huggingface.co/docs/hub/security-pickle). It calls this "not 100% foolproof". The result is a warning on the page, and you decide. Two reports show what got through:

| Report | What was found |
|:--|:--|
| [JFrog, February 2024](https://jfrog.com/blog/data-scientists-targeted-by-malicious-hugging-face-ml-models-with-silent-backdoor/) | Around 100 harmful models. One pickle file opened a reverse shell to an outside address. |
| [HiddenLayer, May 2026](https://www.hiddenlayer.com/research/malware-found-in-trending-hugging-face-repository-open-oss-privacy-filter) | A copy of an OpenAI model page. Its `loader.py` fetched a program that steals passwords. About 244,000 downloads and first place in the trends within 18 hours. |

The second attack needed no pickle. The page asked people to run a script. HiddenLayer believes that the download count was inflated, so a large number is no proof of quality.

Scanners also raise false alarms: in March 2025 JFrog judged [more than 96%](https://jfrog.com/blog/jfrog-and-hugging-face-join-forces-to-expose-malicious-ml-models/) of the models that the pickle scan marked "unsafe" to be harmless.

## Read the card, then pin the file

The **model card** should name the training data, the purpose, the limits and the test results. The **licence** stands there too. "Research only" rules out a customer project, however good the model is.

Then fix the version. The name of a repository points to whatever its owner uploaded last. A **revision** is the hash of one exact state:

<div class="lecture-visual">
  <img src="/static/lecture_assets/mt_pinned_revision.png" alt="A line with four versions. March: you test it. April: small fix. May: account stolen. June: you deploy. With a pinned revision you still get the file from March. With revision main you get whatever is newest.">
  <div class="vis-caption">An invented history. The pinned revision still loads the file from March. The branch "main" loads the version that came after the account was stolen.</div>
</div>

```python
model = AutoModel.from_pretrained(
    "harbor-labs/log-sorter",     # an invented name
    revision="3f9c...",           # the full commit hash
    use_safetensors=True,         # never fall back to pickle
)
```

A hash proves that nothing changed. It says nothing about who made the file. That is the job of a **signature**. The OpenSSF published [version 1.0 of its model signing tool](https://blog.sigstore.dev/model-transparency-v1.0) in April 2025, and NVIDIA [signs the models in its NGC catalogue](https://docs.nvidia.com/nim/large-language-models/latest/reference/model-signature-verification.html) this way. Ask for a signature, but do not expect one everywhere yet.

## What no scan can see

A model can also be harmful in what it learned. An attacker who places texts in the training data can plant a **backdoor**: the model behaves well until a certain phrase appears. In [a study of October 2025](https://www.anthropic.com/research/small-samples-poison), 250 poisoned documents were enough for models of four sizes, from 600 million to 13 billion parameters. That backdoor only made the model write nonsense. The file is clean, the hash is right, and only tests of the behaviour can show it.

> **Security angle:** You already sell this for software: know the origin, check the file, control the version. OWASP lists it as [supply chain risk, LLM04 in the 2026 edition](https://genai.owasp.org/llm2026/llm042026-supply-chain/). Ask a customer who may download models, whether the servers load them from an internal copy, and where the list of approved models is. The lesson AI Governance and Law turns that list into an AI inventory.

<!-- keeps the two boxes apart -->

> **Takeaway:** Treat a model like any other software from the internet. Prefer safetensors, read the card and the licence, pin the revision, and never run a script only because the page asks you to.
