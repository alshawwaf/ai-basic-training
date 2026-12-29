# Tokenisation: Text as Token IDs

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_tokenisation.py](solution_tokenisation.py).

---

## What you will learn

- Why models cannot process raw text — they process integers
- What tokenisation is and how subword tokenisation works
- How vocabulary size affects what a model can represent
- The concept of Out-Of-Vocabulary (OOV) tokens
- What tokens cost, and what a context window is

---

## Concept: Why tokens, not characters or words

There are three natural ways to split text:

| Strategy        | Example for "unhappy" | Vocabulary size   | Effect                                       |
|:----------------|:----------------------|:------------------|:---------------------------------------------|
| Character-level | u, n, h, a, p, p, y   | ~100              | Long sequences, hard to learn semantics      |
| Word-level      | unhappy               | 50,000+           | OOV: a new word like "infostealer" → unknown |
| Subword (BPE)   | un, happy             | 50,000 to 200,000 | Handles new words: "unXYZ" → un + XYZ        |

Modern LLMs use **subword tokenisation** (Byte Pair Encoding or similar). Common words get their own token; rare words are split into subword pieces. This balances vocabulary size against sequence length. The two subword splits in the table are real: the tokenisers of GPT-4 and GPT-4o both produce them.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_subword_split.png" alt="Three rows comparing tokenisation strategies for the word 'unhappy'. Row 1 'Character-level' (grey) shows seven small grey boxes, one per letter: u, n, h, a, p, p, y; subtitle 'vocab ~100; long sequences, no semantic units'. Row 2 'Word-level' (orange) shows one orange box with the whole word 'unhappy'; subtitle 'vocab 50K+; fails on unseen words (→ <UNK>)'. Row 3 'Subword (BPE / GPT-4)' (cyan) shows two cyan boxes: 'un' and 'happy'; subtitle 'vocab 50K-200K; compact, handles new words'.">
  <div class="vis-caption">The same word, split in three ways. Character-level needs 7 tokens for one word. Word-level needs one, but breaks on any word it has not seen. Subword tokenisation takes the best of both: a common piece like "un" is used again and again, and a rare word is split into smaller known pieces.</div>
</div>

---

## Concept: Token IDs

A tokeniser converts text to a sequence of integers:

```text
"Hello world" → ["Hello", " world"] → [9906, 1917]
```

These are the real IDs in GPT-4's tokeniser (`cl100k_base`). GPT-4o's tokeniser (`o200k_base`) produces the same two tokens but numbers them [13225, 2375]. An ID only means something together with its own vocabulary.

**The tokenisation pipeline:**

| Stage           | Example               | What it is             |
|:----------------|:----------------------|:-----------------------|
| Raw text        | `"Hello world"`       | String input           |
| Tokens          | `"Hello"`, `" world"` | Subword pieces         |
| Token IDs       | `9906`, `1917`        | Integers for the model |
| Embedding Layer | vectors per token     | Dense representations  |

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_tokenisation_pipeline.png" alt="A vertical four-stage diagram. Stage 1 'Raw text' shows a grey box containing 'Investigate the ransomware payload immediately' as a string. Stage 2 'Tokens (subword pieces)' shows seven coloured rounded rectangles in a row, each containing one token: 'Invest', 'igate', ' the', ' ransom', 'ware', ' payload', ' immediately'. Stage 3 'Token IDs (integers from a 100k vocabulary)' shows seven numbers below the tokens: 34,976, 65,056, 279, 58,686, 1,698, 7,885, 7,214. Stage 4 'Embedding lookup → vectors fed to the transformer' shows seven '[ … ]' placeholders.">
  <div class="vis-caption">Real GPT-4 tokenisation (cl100k_base) of one sentence. Notice <strong>two different kinds of split</strong>: <em>"Investigate"</em> breaks into <em>"Invest" + "igate"</em> — an arbitrary BPE cut from training frequency — while <em>"ransomware"</em> breaks into <em>"ransom" + "ware"</em>, a split that happens to match the meaning. Common words like <em>"the"</em>, <em>"payload"</em>, and <em>"immediately"</em> each get their own token. The seven integers on the third row are what the model receives. GPT-4o's newer tokeniser needs only six tokens, because <em>" ransomware"</em> is one token there.</div>
</div>

Each integer is a **token ID** — an index into the model's vocabulary. The model's embedding layer converts each ID into a high-dimensional vector.

**Vocabulary sizes of real tokenisers:**

| Tokeniser          | Used by                                     |        Tokens |
|:-------------------|:--------------------------------------------|--------------:|
| Our toy vocabulary | This lab                                    |            20 |
| WordPiece          | `all-MiniLM-L6-v2`, the model in Lesson 4.2 |        30,522 |
| `gpt2`             | GPT-2                                       |        50,257 |
| `cl100k_base`      | GPT-4                                       | about 100,000 |
| `o200k_base`       | GPT-4o and GPT-5                            | about 200,000 |

The GPT tokenisers are public in OpenAI's [tiktoken](https://github.com/openai/tiktoken) library. For Claude, the [token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) endpoint of the API tells you how many tokens a text uses.

> **Try it yourself: the official OpenAI tokenizer**
>
> OpenAI hosts a free tokenizer page at **<https://platform.openai.com/tokenizer>**. Paste any sentence and switch between the model families to see how each one splits the same text. The **Text** view shows the tokens in colour, the **Token IDs** view shows the integers that go to the model.
>
> Paste in `Investigate the ransomware payload immediately` and choose GPT-4. You should see the same 7 tokens and the same IDs as in the picture above.

---

## Concept: Special tokens

LLMs add special tokens that carry structural meaning:

| Token                           | Purpose                                            |
|:--------------------------------|:---------------------------------------------------|
| **`<BOS>` (Begin Of Sequence)** | Marks the start of a prompt                        |
| **`<EOS>` (End Of Sequence)**   | Tells the model to stop generating                 |
| **`<PAD>`**                     | Fills shorter sequences in a batch to equal length |
| **`<UNK>`**                     | Replaces unknown tokens not in vocabulary          |

The names differ per model. GPT models use `<|endoftext|>`, and `all-MiniLM-L6-v2` puts `[CLS]` before and `[SEP]` after every text. GPT tokenisers need no `<UNK>`, because they work on bytes and can split any text. WordPiece still has one: it turns an emoji into `[UNK]`.

**Sequence with special tokens:**

| Position | Token   | Role                      |
|:---------|:--------|:--------------------------|
| **1**    | `<BOS>` | Start of sequence         |
| **2**    | `Hello` | Actual content            |
| **3**    | `world` | Actual content            |
| **4**    | `<EOS>` | End of sequence           |
| **5**    | `<PAD>` | Padding (batch alignment) |
| **6**    | `<PAD>` | Padding (batch alignment) |

---

## Concept: Token economics

Once text is tokens, two practical numbers start to matter:

- **API pricing is per token**, for input and for output, and output usually costs more. A 2,000-token prompt with a 200-token reply is billed as `2000 × input_price + 200 × output_price`.
- **Context windows are measured in tokens.** The model can only "see" a fixed number at once (see the next section).

A useful rule of thumb for English:

> **1 token ≈ 4 characters ≈ 0.75 words.** So 1,000 words ≈ 1,300 tokens.

Security text needs more. CVE IDs, IP addresses, hashes and registry paths are not in the vocabulary as a whole, so they are split into many short pieces. These are counts from the GPT-4 tokeniser (`cl100k_base`):

| Input                                                  | Characters | Tokens | Notes                                                                             |
|:-------------------------------------------------------|-----------:|-------:|:----------------------------------------------------------------------------------|
| `The firewall blocked malicious traffic`               |         38 |      5 | One token per word. The space in front of a word is part of its token.            |
| `Cybersecurity`                                        |         13 |      3 | `Cy` + `ber` + `security`. GPT-4o needs 2: `Cyber` + `security`.                  |
| `CVE-2024-1234`                                        |         13 |      7 | `CVE` + `-` + `202` + `4` + `-` + `123` + `4`                                     |
| `203.0.113.45`                                         |         12 |      7 | `203` + `.` + `0` + `.` + `113` + `.` + `45`                                      |
| A SHA-256 hash (64 characters, such as `e3b0c442...`)  |         64 |     35 | Pieces of one to three characters                                                 |

**Plain English is cheap, security identifiers are expensive.** They get only about 2 characters per token, so a page full of CVE IDs and hashes uses about twice as many tokens as normal text of the same length. Plan for it when you send logs through an API.

---

## Concept: The context window

Once your text is tokens, the model can only "see" a fixed number of them at once. That maximum is the **context window**. Anything beyond it is invisible to the model.

| Model | Context window | Roughly equals |
|---|---|---|
| GPT-3.5 Turbo (2023) | 16,000 tokens | ~12,000 words / ~25 pages |
| GPT-4 Turbo (2023) | 128,000 tokens | ~96,000 words / ~200 pages |
| **Claude Sonnet 4.6** | **1,000,000 tokens** | ~750,000 words / ~1,500 pages |
| GPT-6 Luna | 1,050,000 tokens | ~790,000 words / ~1,600 pages |
| Gemini 3.5 Flash-Lite | 1,048,576 tokens | ~790,000 words / ~1,600 pages |

The last three are the models that the scripts of Lesson 4.3 use. Sizes as of December 2026.

Every token in the request *and* the model's reply counts against the budget:

```text
system prompt + conversation history + your new message + model's reply  ≤  context limit
```

What happens at the limit depends on the software. An API usually rejects the call. A chat program often drops or shortens the oldest messages.

**Why this matters in practice:**

- Pasting a 10 MB log file? Won't fit. You need to **chunk** it or filter first (Lesson 4.4).
- Long incident reports may exceed the window — summarise sections before passing them in.
- A model that "forgets" what you told it 50 messages ago hasn't malfunctioned — it has scrolled out of the window.

<div class="md-callout md-callout-red">
  <strong>The illusion of memory.</strong> LLMs have <strong>no persistent memory</strong> between API calls. The model reads the whole conversation again on every turn, as input tokens. The "memory" inside a chat is the program sending the transcript again. When the transcript no longer fits into the context window, the start is cut or summarised.
</div>

---

## What each task asks you to do

### Task 1: Build a toy vocabulary

Create a word-to-ID mapping from a list of 18 words. Add `<UNK>` (ID=0) and `<EOS>` (ID=19).

### Task 2: Encode a sentence

Write an `encode(text)` function that splits on spaces and maps each word to its ID (or 0 for unknown). Print the token IDs for two example sentences.

### Task 3: Decode back to text

Write a `decode(ids)` function that maps IDs back to words. Confirm you can round-trip: `decode(encode(text)) == text + " <EOS>"`. The extra token is the end mark that `encode` adds.

### Task 4: Observe OOV handling (bonus)

Encode a sentence containing words not in your vocabulary. How does the model's view of the text change when words become `<UNK>`?

---

## Common mistakes

- **`KeyError` when encoding**: Use `.get(word, 0)` instead of `vocab[word]`: the `.get()` with a default handles unknown words gracefully.
- **Decode produces wrong words**: Make sure your reverse vocabulary (ID→word) matches your forward vocabulary exactly. Build it with `{v: k for k, v in vocab.items()}`.
- **A known word becomes `<UNK>`**: The toy vocabulary only knows lower-case words without punctuation, so `Malicious` and `detected.` are both unknown.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
