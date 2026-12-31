# Tokenisation

A neural network multiplies numbers. A log line, an email and a threat report are text. **Tokenisation** closes this gap: it cuts the text into pieces from a fixed list and replaces each piece with its number in that list.

## Why models cut text into pieces of words

There are three ways to cut a text. Single characters give a tiny list, but long sequences in which one element says almost nothing. Whole words give short sequences, but any word that is not on the list is lost, and new malware names appear every week.

Modern models take the middle way and use **subwords**. A common word gets a token of its own. A rare word is built from smaller pieces that are on the list. The picture shows the three ways for the word "unhappy":

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_subword_split.png" alt="Three rows show the word 'unhappy' cut in three ways. Character level: seven boxes with one letter each. Word level: one box with the whole word. Subword level: two boxes, 'un' and 'happy'.">
  <div class="vis-caption">One word, cut in three ways. The subword split is a real one: the tokenisers of GPT-4 and GPT-4o both produce "un" and "happy".</div>
</div>

## How a tokeniser learns its pieces

Nobody writes the list by hand. The usual method is **byte pair encoding** (BPE). It starts with single bytes and looks through a large amount of text for the two neighbours that appear together most often. It joins them into a new piece, and then it repeats the search. After some 100,000 joins the list is complete.

So the cuts follow frequency, not meaning. GPT-4's tokeniser splits "ransomware" into "ransom" and "ware", which happens to make sense. It splits "Investigate" into "Invest" and "igate", which does not.

The space in front of a word belongs to the token. GPT-4o's tokeniser has one token for "ransomware" with a space in front. At the start of a text there is no space, and the same word needs three: "r", "ansom" and "ware".

## From text to token IDs

The model never sees the pieces themselves. It receives their positions in the list, the **token IDs**. The picture follows one sentence through all four stages:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_tokenisation_pipeline.png" alt="Four stages from top to bottom. The text 'Investigate the ransomware payload immediately' becomes seven tokens: Invest, igate, the, ransom, ware, payload, immediately. Each token becomes an ID, for example 34,976 for Invest and 279 for the. Each ID then becomes a vector.">
  <div class="vis-caption">Real tokens and IDs from GPT-4's tokeniser, cl100k_base. The newer tokeniser of GPT-4o cuts the same sentence into six tokens with other IDs.</div>
</div>

An ID means something only together with its own list. "Hello world" is 9906, 1917 for GPT-4 and 13225, 2375 for GPT-4o. The numbers also have no order: token 1917 is not "more" than token 279. The step Embeddings shows how the model gives them a meaning.

You can try this with your own text on OpenAI's free [tokenizer page](https://platform.openai.com/tokenizer).

## Tokens that are not text

Every list also holds a few **special tokens** that mark structure. Their names differ from model to model:

| Token | What it does |
|:--|:--|
| `<EOS>`, end of sequence | Marks the end. When the model predicts it, the answer stops |
| `<BOS>`, begin of sequence | Marks the start of a text |
| `<PAD>`, padding | Fills short texts, so that all texts in a batch have the same length |
| `<UNK>`, unknown | Replaces a word that is not on the list |

In the lab you build a list of 20 tokens: 18 words, `<UNK>` and `<EOS>`. It cuts text at the spaces, so you can check every ID by eye.

> **Security angle:** A filter model and the model behind it may cut the same text differently. The [TokenBreak](https://arxiv.org/abs/2506.07948) research of 2025 used this. One extra letter, as in "finstructions", changed the tokens so much that some filters missed the attack. The target model still understood the sentence. Filters with BPE or WordPiece tokenisers were affected. So one text filter in front of an LLM is not enough: test it with misspelt attacks too.

<!-- keeps the two boxes apart -->

> **Takeaway:** A model does not read words. It reads numbers that stand for pieces of text, and the cuts between them follow frequency, not meaning.
