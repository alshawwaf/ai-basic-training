# Across GPUs

Why does a model need eight GPUs, or sixteen? The first reason is not speed. The settings do not fit into the memory of one. So the board is cut into pieces, and from then on the pieces have to talk to each other for every token.

## The settings do not fit

The memory for the settings is the number of knobs times the bits for each. A byte has 8 bits, so GPT-3 at 16 bits needs 175 billion × 2 bytes = **350 GB**. One [NVIDIA H100](https://www.nvidia.com/en-us/data-center/h100/) in the usual server version holds 80 GB.

| Model | Bits per knob | Memory for the settings | GPUs of 80 GB, at least |
|:--|--:|--:|--:|
| GPT-3 | 16 | 350 GB | 5 |
| GPT-3 | 8 | 175 GB | 3 |
| DeepSeek-V3 | 16 | 1,342 GB | 17 |
| DeepSeek-V3 | 8 | 671 GB | 9 |

Look at the last line. Even at 8 bits, DeepSeek-V3 does not fit into one server with eight such GPUs, which hold 640 GB together. In practice more GPUs are needed than the table says, because the memory must also hold the kept results of every running conversation.

## Two ways to cut

**Slices, inside a server.** Every layer is divided across the eight GPUs. GPT-3 at 16 bits puts about 44 GB on each. No GPU can finish a layer alone, so they exchange results at every layer, 96 layers deep. That needs the direct links between the GPUs of one server.

**Blocks of layers, across servers.** With two servers, the first takes layers 1 to 48 and the second layers 49 to 96. The first finishes its half and passes the result on. The numbers cross the network between the servers once per pass.

<div class="lecture-visual"><img src="/static/lecture_assets/af_slices_blocks.png" alt="Two ways to cut a model. Left: one server holds layers 1 to 96, and lines join all eight GPUs at every layer. Right: server 1 holds layers 1 to 48, server 2 layers 49 to 96, with a single arrow over the network between them."><div class="vis-caption">Every horizontal line is an exchange between the eight GPUs of a server. Between two servers there is one arrow. The drawing shows 12 lines for the 96 layers.</div></div>

| | Slices | Blocks of layers |
|:--|:--|:--|
| What is divided | Every layer | The stack of layers |
| Exchange | At every layer | Once per pass |
| Runs over | Direct links between GPUs | The network between servers |
| Usual place | Inside one server | Between servers |

The rule behind it: put the frequent conversation where the wire is short. The documentation of [vLLM](https://docs.vllm.ai/en/stable/serving/parallelism_scaling/), a widely used program for running models, recommends the same split: slices for the GPUs of a server, blocks for the servers.

## The wait costs more than the data

What crosses between the two servers is small. One token of GPT-3 is 12,288 numbers. At 16 bits each that is about 25 KB, less than a small picture. But the second server can do nothing for this token until it arrives. In an answer of 650 tokens, that wait happens 650 times.

So the network between GPUs is built for short delays first. Any device placed in this path would be paid for again with every token.

> **Security angle:** This exchange often travels unprotected. The [vLLM security page](https://docs.vllm.ai/en/stable/usage/security/) says that the communication between nodes is not secure by default, and it recommends an isolated network with firewall rules around it. Ask a customer who else shares the network of the GPU servers. "Internal" is not an answer.

<!-- keeps the two boxes apart -->

> **Takeaway:** A large model is split because its settings do not fit into one GPU. Slices stay inside a server, blocks of layers go across servers, and every pass has to wait for the wire.
