# Export

Training is over. What does the lab hand over? Not a program that thinks, and not the library it has read. It hands over a file with numbers. Anyone who has to protect an AI project should know what is in that file, because it is the most valuable object in the building.

## The model is a file of settings

The export writes the setting of every knob into a file, table by table. For the toy that is three tables of 36 numbers. The training text, the errors and the feedback did their work and are not written down.

| | In the file? | Why |
|:--|:--|:--|
| The setting of every knob | Yes | This is the model |
| The training text | No | It shaped the settings, but it is not stored as text |
| The errors and the feedback | No | They were needed only to find the settings |

"Not stored as text" does not mean "cannot come out". Researchers have recovered [thousands of training examples](https://proceedings.iclr.cc/paper_files/paper/2025/hash/cce0e917b050208170151f77b497fc71-Abstract-Conference.html) from the answers of ChatGPT. A model trained on confidential documents therefore deserves the same protection as the documents.

## Fewer notches, smaller file

A setting does not need endless precision. Rounding each one to a fixed set of notches is called **quantisation**, and it is the common way to make a model fit on smaller hardware. Four bits can name 16 notches, eight bits 256.

| Bits per setting | Notches | File of the toy | Largest change in a right word's score |
|--:|--:|--:|--:|
| 16 | 65,536 | 216 bytes | none |
| 8 | 256 | 108 bytes | 0.01 points |
| 4 | 16 | 54 bytes | 0.1 points |
| 2 | 4 | 27 bytes | 0.5 points |

The toy tolerates this so well because training pushed most of its knobs to one end of the dial: 95% open or nearly shut. A real model is less forgiving. How far it can be rounded has to be measured with a test, like any other change.

## One file, many machines

A new machine starts blank. Any machine with the same build can load the file. It sets every knob and then locks it: from here on nothing turns. The same file can be copied to one server or to a thousand.

This is the turning point of the whole story. **Training** sets the knobs. **Inference** runs them. A model in use does not learn from your question by itself. The operator may store your question and use it for the next training, but that is a decision in a contract, not something the machine does.

> **Security angle:** Treat the model file in two ways. Going out, it is the crown jewels: whoever copies it owns the model. Coming in, it is untrusted code. Older model files use Python's pickle format, which [can run commands when it is loaded](https://huggingface.co/docs/hub/security-pickle). The newer safetensors format is built to hold data and no code. Ask customers which format they allow and where they download from.

<!-- keeps the two boxes apart -->

> **Takeaway:** The model is a file, and a file can be copied, stolen or swapped. Training sets the knobs; inference only runs them.
