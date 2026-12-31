# Lab: Vocabulary Limits

You send a sentence about ransomware through your tokeniser and measure how much of it survives. This lab continues the file `01_tokenisation.py` from the step Tokenisation. If you do not have it, do that lab first. It takes a few minutes.

## Step 1: Encode a sentence with unknown words

Before you run this, count: how many of the eight words are in the vocabulary of 20?

Add the code to the end of your file. `encode` and `decode` are the functions you already have:

```python
oov_sentence = "the ransomware encrypted all files on the endpoint"
oov_encoded = encode(oov_sentence)
oov_decoded = decode(oov_encoded)

print(f"\nOriginal : {oov_sentence}")
print(f"Encoded : {oov_encoded}")
print(f"Decoded : {oov_decoded}")
```

```text
Original : the ransomware encrypted all files on the endpoint
Encoded : [1, 0, 0, 0, 0, 0, 1, 15, 19]
Decoded : the <UNK> <UNK> <UNK> <UNK> <UNK> the endpoint <EOS>
```

Only three of the eight words survive: "the" twice and "endpoint". The name `oov` stands for **out of vocabulary**, the usual term for a word that is not on the list.

## Step 2: Say what was lost

Look at the five zeros. "ransomware" and "files" have the same number, so a model behind this tokeniser cannot tell an attack from a file. Print the finding as the last lines of your script:

```python
print("Note: ransomware, encrypted, all, files, on -> all become <UNK> (ID 0). "
      "The model cannot distinguish between these unknown words.")

print("\nDone: you encoded text as token IDs and saw what an unknown word loses.")
```

The script is now complete and does the same as [solution_tokenisation.py](../solution_tokenisation.py). The solution also prints a heading above each task.

## Step 3: Find words that are lost by accident

An unknown word is not always a rare one. Try this line, then remove it again, because the finished script does not have it:

```python
print(encode("Malicious traffic detected."))
```

```text
[0, 13, 0, 19]
```

"malicious" and "detected" are both on the list, yet two of the three words are lost. The vocabulary knows neither the capital M nor the full stop. You could change the text to lower case and cut off the punctuation, but then "US" and "us" become the same word.

## Compare with a real tokeniser

A subword tokeniser has none of these problems. Open OpenAI's [tokenizer page](https://platform.openai.com/tokenizer) and paste the ransomware sentence, or type it if you prefer:

1. Count the tokens. With the tokeniser of GPT-4o every word of this sentence is one token, so you get eight.
2. Delete everything except the word "ransomware". It now needs three tokens, because the space in front of it is gone.
3. Paste a line from a log and compare the number of characters with the number of tokens.

Do not paste real customer logs into a public page. Change the addresses and names first.
