# Vocabulary Limits

Take the sentence "the ransomware encrypted all files on the endpoint" and a model that knows 20 words. Five of the eight words are missing from its list, among them the ones that matter. Real tokenisers avoid this loss, but two limits remain: the price of odd strings and the size of the window.

## What an unknown word costs

A word-level tokeniser replaces every word that it does not know with the same token, `<UNK>`. In the lab the sentence comes back like this:

```text
the <UNK> <UNK> <UNK> <UNK> <UNK> the endpoint <EOS>
```

"ransomware" and "files" now have the same number, 0. The model cannot tell them apart, and no later layer can bring the difference back. In security this hurts more than elsewhere, because the rare word in an alert is usually the interesting one.

## Subwords keep every character

A subword tokeniser never has to give up. It cuts an unknown word into smaller pieces until each piece is on its list. GPT-4o's tokeniser has no entry for "infostealer", so it writes "inf", "oste" and "aler". Three tokens instead of one, but nothing is lost.

The lists of real tokenisers are much longer than the one in the lab:

| Tokeniser | Used by | Tokens in the list |
|:--|:--|--:|
| Toy vocabulary | The lab | 20 |
| WordPiece | `all-MiniLM-L6-v2` | 30,522 |
| `gpt2` | GPT-2 | 50,257 |
| `cl100k_base` | GPT-4 | about 100,000 |
| `o200k_base` | GPT-4o and GPT-5 | about 200,000 |

A longer list gives shorter sequences, but each entry needs its own row of numbers inside the model. Today's lists are a compromise between the two.

## Security text needs more tokens

Plain English needs about [one token for four characters](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them), or three quarters of a word. Addresses, CVE numbers and hashes are not on any list as a whole, so they fall into short pieces. These counts are measured with `o200k_base`:

| Text | Characters | Tokens | Characters per token |
|:--|--:|--:|--:|
| `The firewall blocked malicious traffic` | 38 | 5 | 7.6 |
| `CVE-2024-1234` | 13 | 8 | 1.6 |
| `203.0.113.45` | 12 | 7 | 1.7 |
| A SHA-256 hash | 64 | 35 | 1.8 |
| One firewall log line | 84 | 40 | 2.1 |

The log line holds a time, a host, two addresses, a port and a rule number. An English sentence that says roughly the same has 96 characters and needs only 18 tokens.

API providers charge for each token, for the input and for the output. So a page of logs costs about twice as much as a page of prose of the same length.

## The context window is a hard limit

A model can read only a fixed number of tokens at once, its **context window**. The instructions, the conversation so far, your new text and the answer all share it. The hosted models used in the lesson Working with LLM APIs offer about one million tokens (December 2026).

That sounds like a lot, until you send logs. One million tokens hold about 25,000 lines like the one above. A 10 MB log file has about 119,000 such lines and needs 4.8 million tokens. It does not fit. You filter it first, or you retrieve only the parts that matter.

The window also explains why a long chat seems to forget. The model has no memory between two calls: the program sends the whole conversation again each time. When it no longer fits, the oldest part is cut off or summarised.

> **Security angle:** An attacker can turn the price per token against you. If a public chatbot accepts text of any length, a script can send very long inputs all night. OWASP lists this as [unbounded consumption](https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/), and the version that aims at the bill is called "denial of wallet". Limit the input length, limit the requests per user, and set an alarm on the daily token count.

<!-- keeps the two boxes apart -->

> **Takeaway:** Modern tokenisers lose no text, but logs and identifiers cost about twice as many tokens as prose. Count the tokens before you design the pipeline.
