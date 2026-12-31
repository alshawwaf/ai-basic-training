# Retrieval

An analyst asks the assistant about zero trust and gets a confident answer about lateral movement. Most people blame the language model. Often the model did its job, and the search gave it the wrong page. This step is about the search: how to test it on its own, and how to repair it.

## The search you know, with one change

You built this machine in the lesson HuggingFace Pre-trained Models: encode the texts once, encode the question, compare, sort, and return the best *k*. The model and the formula stay the same. Two things are different now:

| | Semantic search | Retrieval for RAG |
|:--|:--|:--|
| One vector stands for | A whole document | One chunk |
| A hit returns | A title that a person opens | The text, for a prompt |

So you keep the text of every chunk next to its vector, together with the name of its document. The lab does this for six security documents, which become 12 chunks.

## The rank counts, not the score

People expect a good match to score 0.9. Look at the lab's results for "What event ID to look for with Mimikatz?":

| Rank | Score | Chunk from | The text says |
|--:|--:|:--|:--|
| 1 | 0.25 | mimikatz | "... using Sysmon Event ID 10 ..." |
| 2 | 0.15 | phishing | "... using OSINT from LinkedIn ..." |
| 3 | 0.13 | lateral_movement | "... Event ID 4624 type 3 ..." |

The best score is only 0.25, and the search is right. Compare scores inside one question, never between two questions. What you want to know is how far down the list the right document stands.

## One number for the whole search

One good answer proves little. Collect the questions that people really ask, and note the right document for each one. Then run them all. The **reciprocal rank** of a question is 1 divided by the rank of the first right hit: 1 for first place, 0.5 for second place, and 0 if the right document is not in the top 5. The average is the **mean reciprocal rank**, or MRR.

The lab has three easy questions and reaches 1.0. Then a fourth one arrives: "What does zero trust mean?" Now the chunk size matters:

| Chunk size, overlap | Chunks | Rank for each question | MRR |
|:--|--:|:--|--:|
| 60, 15 words | 12 | 1, 1, 1, not in the top 5 | 0.75 |
| 30, 10 words | 21 | 1, 1, 1, 1 | 1.00 |
| 20, 5 words | 27 | 1, 1, 2, 1 | 0.88 |

Zero trust is one sentence in the segmentation document. In a chunk of 60 words it drowns among other topics. With 30 words it has room to count. With 20 words another question gets worse, so smaller is not always better.

## How many chunks to send, and when to send none

**Top-k** always returns k chunks, even if nothing fits. A **minimum score** returns only the chunks above a limit, and sometimes none. Start with the top 3. A limit sounds safer, but look at two questions from the next lab:

| Question | Answer in the documents? | Best score |
|:--|:--|--:|
| How can I prevent lateral movement between network segments? | yes | 0.28 |
| What is the best antivirus software to buy? | no | 0.26 |

There is almost no room between them. A limit has to be measured for your model, your documents and your chunk size, and it only removes the clear misses.

## If the right chunk is not first

Work from the cheapest repair to the most expensive one:

1. **Look at the chunk.** Is the fact whole, and is it alone enough to count?
2. **Change the size or the overlap**, and run the test again.
3. **Add a keyword search** if the questions contain names or CVE numbers.
4. **Filter by metadata**, such as product, customer or date.
5. **Re-rank:** a second model reads the question together with each of the best 20 hits and sorts them again.

> **Security angle:** During an incident nobody checks which page an answer came from. If the search returns the runbook for the wrong product, the model turns it into fluent, wrong instructions. So ask a vendor for two separate numbers: how often the right document is found, and how often the answer is right. If only the second one exists, nobody can say which part failed.

> **Takeaway:** Test the search before you connect a language model to it. A model cannot answer from a page that it never received.
